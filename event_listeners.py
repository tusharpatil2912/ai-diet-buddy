from collections.abc import Callable

from crewai.events import (
    AgentLogsStartedEvent,
    BaseEventListener,
    CrewKickoffCompletedEvent,
    CrewKickoffFailedEvent,
    CrewKickoffStartedEvent,
    TaskCompletedEvent,
    TaskFailedEvent,
    TaskStartedEvent,
    ToolUsageErrorEvent,
    ToolUsageFinishedEvent,
    ToolUsageStartedEvent,
)


ProgressCallback = Callable[[str], None]


class UIProgressEventListener(BaseEventListener):
    """Publishes concise progress messages from CrewAI events to the UI."""

    def __init__(self):
        self._progress_callback: ProgressCallback | None = None
        super().__init__()

    def set_progress_callback(self, callback: ProgressCallback | None):
        self._progress_callback = callback

    def _emit(self, message: str):
        if not self._progress_callback:
            return

        try:
            self._progress_callback(message)
        except Exception:
            # Never let UI callback failures break crew execution.
            pass

    @staticmethod
    def _compact_text(value: object, fallback: str) -> str:
        text = " ".join(str(value or "").split()).strip()
        return text or fallback

    def setup_listeners(self, crewai_event_bus):
        @crewai_event_bus.on(CrewKickoffStartedEvent)
        def on_crew_started(source, event):
            crew_name = self._compact_text(getattr(event, "crew_name", ""), "Crew")
            self._emit(f"Crew started: {crew_name}")

        @crewai_event_bus.on(CrewKickoffCompletedEvent)
        def on_crew_completed(source, event):
            crew_name = self._compact_text(getattr(event, "crew_name", ""), "Crew")
            self._emit(f"Crew completed: {crew_name}")

        @crewai_event_bus.on(CrewKickoffFailedEvent)
        def on_crew_failed(source, event):
            error_text = self._compact_text(getattr(event, "error", ""), "Unknown error")
            self._emit(f"Crew failed: {error_text}")

        @crewai_event_bus.on(AgentLogsStartedEvent)
        def on_agent_started(source, event):
            agent_role = self._compact_text(getattr(event, "agent_role", ""), "Agent")
            self._emit(f"Agent started: {agent_role}")

        @crewai_event_bus.on(TaskStartedEvent)
        def on_task_started(source, event):
            task_name = self._compact_text(getattr(event, "task_name", ""), "Task")
            agent_role = self._compact_text(getattr(event, "agent_role", ""), "Agent")
            self._emit(f"Task started: {task_name} ({agent_role})")

        @crewai_event_bus.on(ToolUsageStartedEvent)
        def on_tool_started(source, event):
            tool_name = self._compact_text(getattr(event, "tool_name", ""), "Tool")
            agent_role = self._compact_text(getattr(event, "agent_role", ""), "Agent")
            self._emit(f"Tool running: {tool_name} ({agent_role})")

        @crewai_event_bus.on(ToolUsageFinishedEvent)
        def on_tool_finished(source, event):
            tool_name = self._compact_text(getattr(event, "tool_name", ""), "Tool")
            self._emit(f"Tool completed: {tool_name}")

        @crewai_event_bus.on(ToolUsageErrorEvent)
        def on_tool_error(source, event):
            tool_name = self._compact_text(getattr(event, "tool_name", ""), "Tool")
            self._emit(f"Tool failed: {tool_name}")

        @crewai_event_bus.on(TaskCompletedEvent)
        def on_task_completed(source, event):
            task_name = self._compact_text(getattr(event, "task_name", ""), "Task")
            agent_role = self._compact_text(getattr(event, "agent_role", ""), "Agent")
            self._emit(f"Agent completed task: {agent_role} ({task_name})")

        @crewai_event_bus.on(TaskFailedEvent)
        def on_task_failed(source, event):
            task_name = self._compact_text(getattr(event, "task_name", ""), "Task")
            self._emit(f"Task failed: {task_name}")


# Instantiate once so handlers are registered and stay active.
ui_progress_event_listener = UIProgressEventListener()
