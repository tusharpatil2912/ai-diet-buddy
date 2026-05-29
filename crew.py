from crewai import Crew, Process
import sys
import time
from agents import (
    medical_agent,
    nutrition_agent,
    recipe_agent,
    meal_schedule_agent,
    grocery_agent,
    calorie_agent,
    summary_agent
)

from tasks import create_tasks
from event_listeners import ui_progress_event_listener


def _ensure_utf8_stdio():
    """Avoid Windows cp1252 encoding crashes when CrewAI logs emoji characters."""
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

def run_crew(patient_data, progress_callback=None):
    _ensure_utf8_stdio()

    ui_progress_event_listener.set_progress_callback(progress_callback)

    tasks = create_tasks(patient_data)

    crew = Crew(
        agents=[
            medical_agent,
            nutrition_agent,
            recipe_agent,
            meal_schedule_agent,
            grocery_agent,
            calorie_agent,
            summary_agent
        ],

        tasks=tasks,

        process=Process.sequential,

        verbose=True
    )

    max_attempts = 3
    result = None
    try:
        for attempt in range(1, max_attempts + 1):
            try:
                result = crew.kickoff()
                break
            except Exception as exc:
                error_text = str(exc).lower()
                is_transient = (
                    "none or empty" in error_text
                    or "rate limit" in error_text
                    or "rate_limit" in error_text
                    or "temporarily unavailable" in error_text
                )
                if (not is_transient) or attempt == max_attempts:
                    raise

                # Exponential backoff for transient LLM/provider failures.
                wait_seconds = 2 ** attempt
                if progress_callback:
                    try:
                        progress_callback(
                            f"Transient LLM error detected; retrying crew run in {wait_seconds}s "
                            f"(attempt {attempt}/{max_attempts})."
                        )
                    except Exception:
                        pass
                time.sleep(wait_seconds)
    finally:
        # Avoid leaking callbacks between Streamlit reruns.
        ui_progress_event_listener.set_progress_callback(None)

    return result