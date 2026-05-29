import streamlit as st
import time
import json
import textwrap
from concurrent.futures import ThreadPoolExecutor
from queue import Empty, Queue

from crew import run_crew
from tools.body_metrics_tool import calculate_body_metrics

try:
    from fpdf import FPDF
    from fpdf.enums import XPos, YPos
except ImportError:
    FPDF = None


_REQUIRED_SECTIONS = [
    "Clinical Summary",
    "Medical Restrictions & Cautions",
    "Nutrition Targets",
    "Meal Plan Highlights",
    "Calorie Summary",
    "Daily Meal Timing",
    "Weekly Grocery Checklist",
]


def _normalize_markdown_text(text):
    """Normalize agent output text so Streamlit can render it as Markdown."""
    if not text:
        return ""

    normalized = str(text).strip()
    # Crew outputs sometimes contain escaped newlines; convert them for display.
    normalized = normalized.replace("\\n", "\n")
    normalized = normalized.replace("\\t", "    ")

    # Remove common agent scaffold if present.
    if "Final Answer:" in normalized:
        normalized = normalized.split("Final Answer:", 1)[1].strip()

    return normalized


def _extract_task_title(task, index):
    summary = getattr(task, "summary", "")
    name = getattr(task, "name", "")
    title = summary or name or f"Task {index}"
    return " ".join(str(title).split()).strip()


def _validate_patient_inputs(name, medical_conditions, doctor_notes, height_cm):
    errors = []
    if not str(name).strip():
        errors.append("Patient name is required.")

    if height_cm < 120 or height_cm > 230:
        errors.append("Height should be between 120 cm and 230 cm.")

    if not str(medical_conditions).strip() and not str(doctor_notes).strip():
        errors.append("Provide either medical conditions or doctor recommendations.")

    return errors


def _validate_structured_output(final_text):
    missing = [section for section in _REQUIRED_SECTIONS if section.lower() not in final_text.lower()]
    return missing


def _build_result_payload(result, patient_profile):
    tasks_output = getattr(result, "tasks_output", [])
    task_items = []
    for index, task in enumerate(tasks_output, start=1):
        task_items.append(
            {
                "step": index,
                "title": _extract_task_title(task, index),
                "output": _normalize_markdown_text(getattr(task, "raw", "")),
            }
        )

    return {
        "generated_at": int(time.time()),
        "patient_profile": patient_profile,
        "final_diet_plan": _normalize_markdown_text(getattr(result, "raw", "")),
        "task_outputs": task_items,
    }


def _sanitize_pdf_text(value):
    text = _normalize_markdown_text(value)
    return text.encode("latin-1", "replace").decode("latin-1")


def _pdf_write_wrapped_text(pdf, text, *, width, line_height=7, wrap_width=90):
    safe_text = _sanitize_pdf_text(text)
    paragraphs = safe_text.splitlines() or [""]

    for paragraph in paragraphs:
        if not paragraph.strip():
            pdf.ln(line_height)
            continue

        wrapped_lines = textwrap.wrap(
            paragraph,
            width=wrap_width,
            break_long_words=True,
            break_on_hyphens=True,
        ) or [paragraph]

        for wrapped_line in wrapped_lines:
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(width, line_height, wrapped_line)


def _build_pdf_bytes(payload):
    if FPDF is None:
        return None

    try:
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, "AI Dietitian - Final Report", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(2)

        pdf.set_font("Helvetica", "", 11)
        content_width = pdf.w - pdf.l_margin - pdf.r_margin
        profile = payload.get("patient_profile", {})
        profile_lines = [
            f"Name: {profile.get('name', '')}",
            f"Age: {profile.get('age', '')}",
            f"Weight (kg): {profile.get('weight_kg', '')}",
            f"Height (cm): {profile.get('height_cm', '')}",
            f"Goal: {profile.get('goal', '')}",
            f"Diet Type: {profile.get('diet_type', '')}",
        ]

        for line in profile_lines:
            _pdf_write_wrapped_text(pdf, line, width=content_width, line_height=7, wrap_width=100)

        pdf.ln(4)
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "Final Diet Plan", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 11)
        _pdf_write_wrapped_text(pdf, payload.get("final_diet_plan", ""), width=content_width, line_height=7, wrap_width=95)

        pdf_output = pdf.output(dest="S")
        if isinstance(pdf_output, str):
            return pdf_output.encode("latin1")
        return bytes(pdf_output)
    except Exception:
        return None


def _render_clinical_summary_card(metrics):
    st.markdown("## Clinical Summary")
    card_col1, card_col2 = st.columns(2)
    card_col1.markdown(
        f"**BMI**  \n{metrics['bmi']}"
    )
    card_col2.markdown(
        f"**BMI Category**  \n{metrics['bmi_category']}"
    )
    card_col3, card_col4 = st.columns(2)
    card_col3.markdown(
        f"**BMR (kcal/day)**  \n{metrics['bmr_kcal']}"
    )
    card_col4.markdown(
        f"**TDEE (kcal/day)**  \n{metrics['tdee_kcal']}"
    )


def render_crew_result(result, clinical_metrics, patient_profile):
    """Render Crew output in a readable Markdown format."""
    final_text = _normalize_markdown_text(getattr(result, "raw", ""))

    _render_clinical_summary_card(clinical_metrics)

    missing_sections = _validate_structured_output(final_text)
    if missing_sections:
        st.warning(
            "Final plan missed required sections: " + ", ".join(missing_sections)
        )

    if final_text:
        st.markdown("## Final Diet Plan")
        st.markdown(final_text)

    tasks_output = getattr(result, "tasks_output", [])

    if tasks_output:
        st.markdown("---")
        st.markdown("## Step-by-Step Agent Outputs")
        for index, task in enumerate(tasks_output, start=1):
            task_title = _extract_task_title(task, index)
            task_text = _normalize_markdown_text(getattr(task, "raw", ""))
            if task_text:
                st.markdown(f"### {index}. {task_title}")
                st.markdown(task_text)

    if not final_text and not tasks_output:
        # Fallback for unexpected result shapes.
        st.markdown(_normalize_markdown_text(result))

    payload = _build_result_payload(result, patient_profile)
    st.session_state.report_payload = payload
    st.session_state.clinical_metrics = clinical_metrics

    st.markdown("---")
    st.markdown("## Download Report")
    st.download_button(
        label="Download JSON",
        data=json.dumps(payload, indent=2),
        file_name="diet_plan_report.json",
        mime="application/json",
        key="download-json-button",
    )

    pdf_bytes = _build_pdf_bytes(payload)
    if not pdf_bytes:
        st.info("Install fpdf2 to enable PDF download.")
    else:
        st.download_button(
            label="Download PDF",
            data=pdf_bytes,
            file_name="diet_plan_report.pdf",
            mime="application/pdf",
            key="download-pdf-button",
        )

st.set_page_config(
    page_title="AI Dietitian Assistant",
    layout="wide"
)

if "report_payload" not in st.session_state:
    st.session_state.report_payload = None

if "clinical_metrics" not in st.session_state:
    st.session_state.clinical_metrics = None

st.title("🥗 AI Dietitian & Nutrition Assistant")

left_col, right_col = st.columns([3, 7], gap="large")

with left_col:
    st.subheader("Patient Information")

    name = st.text_input("Patient Name")

    age = st.number_input("Age", 1, 100)

    weight = st.number_input("Weight (kg)", 20, 200)

    height_cm = st.number_input("Height (cm)", 120, 230, 170)

    sex = st.selectbox(
        "Biological Sex (for BMR estimate)",
        ["Female", "Male"]
    )

    activity_level = st.selectbox(
        "Activity Level",
        [
            "sedentary",
            "light",
            "moderate",
            "active",
            "very_active"
        ],
        index=2,
    )

    goal = st.selectbox(
        "Health Goal",
        [
            "Weight Loss",
            "Weight Gain",
            "Muscle Gain",
            "Diabetes Control"
        ]
    )

    diet_type = st.selectbox(
        "Diet Preference",
        [
            "Vegetarian",
            "Non-Vegetarian"
        ]
    )

    medical_conditions = st.text_area(
        "Medical Conditions"
    )

    doctor_notes = st.text_area(
        "Doctor Recommendations"
    )

    generate_plan = st.button("Generate Diet Plan")

with right_col:
    st.subheader("Generated Plan")

    if not generate_plan and st.session_state.get("report_payload") and st.session_state.get("clinical_metrics"):
        st.caption("Previously generated results are shown below. Generate again to refresh.")
        render_crew_result(
            result=type("StoredResult", (), {"raw": st.session_state.report_payload["final_diet_plan"], "tasks_output": []})(),
            clinical_metrics=st.session_state.clinical_metrics,
            patient_profile=st.session_state.report_payload["patient_profile"],
        )

    if generate_plan:
        st.session_state.report_payload = None
        st.session_state.clinical_metrics = None

        input_errors = _validate_patient_inputs(name, medical_conditions, doctor_notes, height_cm)
        if input_errors:
            for err in input_errors:
                st.error(err)
            st.stop()

        clinical_metrics = calculate_body_metrics(
            height_cm=float(height_cm),
            weight_kg=float(weight),
            age=int(age),
            sex=str(sex),
            activity_level=str(activity_level),
        )

        patient_profile = {
            "name": str(name).strip(),
            "age": int(age),
            "weight_kg": float(weight),
            "height_cm": float(height_cm),
            "sex": str(sex),
            "activity_level": str(activity_level),
            "goal": str(goal),
            "diet_type": str(diet_type),
            "medical_conditions": str(medical_conditions).strip() or "Not provided",
            "doctor_notes": str(doctor_notes).strip() or "Not provided",
        }

        patient_data = f"""
        Name: {patient_profile['name']}
        Age: {age}
        Weight: {weight}
        Height (cm): {height_cm}
        Sex: {sex}
        Activity Level: {activity_level}
        Goal: {goal}
        Diet Type: {diet_type}
        Medical Conditions: {patient_profile['medical_conditions']}
        Doctor Notes: {patient_profile['doctor_notes']}
        """

        progress_queue = Queue()
        progress_log = []
        status = st.status("Starting CrewAI execution...", state="running", expanded=True)
        status_progress = status.empty()
        status_progress.markdown("### Live Progress\n- Waiting for first event...")

        def on_progress(message):
            progress_queue.put(str(message))

        def flush_progress_updates():
            updated = False

            while True:
                try:
                    progress_log.append(progress_queue.get_nowait())
                    updated = True
                except Empty:
                    break

            if not updated:
                return

            status.update(label=progress_log[-1], state="running", expanded=True)
            recent_messages = "\n".join(f"- {item}" for item in progress_log)
            status_progress.markdown(f"### Live Progress\n{recent_messages}")

        try:
            with ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(run_crew, patient_data, on_progress)

                while not future.done():
                    flush_progress_updates()
                    time.sleep(0.1)

                flush_progress_updates()
                result = future.result()

            status.update(label="Crew execution completed.", state="complete", expanded=True)
            st.success("Diet Plan Generated!")
            render_crew_result(result, clinical_metrics, patient_profile)
        except Exception as exc:
            flush_progress_updates()
            status.update(label="Crew execution failed.", state="error", expanded=True)
            st.error(f"Failed to generate plan: {exc}")
    else:
        st.info("Fill the form on the left and click Generate Diet Plan.")