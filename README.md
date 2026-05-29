# AI Dietitian and Nutrition Assistant

An AI-powered, multi-agent nutrition planning application built with Streamlit and CrewAI.

The app collects patient details and generates a practical 1-week diet response with:
- Medical restrictions and caution notes
- Nutrition targets
- Meal plan highlights
- Calorie summary
- Daily meal timing
- Weekly grocery checklist

It also includes:
- BMI, BMR, and TDEE estimation
- Real-time CrewAI progress updates in UI
- Structured final output validation
- JSON and PDF report download

## Tech Stack

- Python 3.10+
- Streamlit
- CrewAI
- LiteLLM
- Groq model backend
- SerperDevTool for calorie lookup
- fpdf2 for PDF export

## Project Structure

- `app.py`: Streamlit UI, validations, rendering, report export
- `crew.py`: Crew assembly and execution
- `agents.py`: Agent definitions and tool wiring
- `tasks.py`: Task sequence and output constraints
- `event_listeners.py`: Runtime progress events
- `tools/calorie_tool.py`: Calorie lookup and parsing
- `tools/body_metrics_tool.py`: BMI/BMR/TDEE calculations
- `requirements.txt`: Python dependencies

## Prerequisites

- Python 3.10 or newer
- Internet connectivity (for model/tool calls)
- API keys:
  - `GROQ_API_KEY`
  - `SERPER_API_KEY`

## Setup

1. Create and activate virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Windows CMD:

```cmd
.venv\Scripts\activate.bat
```

2. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

3. Create `.env` file in project root:

```env
GROQ_API_KEY=your_groq_api_key
SERPER_API_KEY=your_serper_api_key
```

## Run the App

```bash
streamlit run app.py
```

Open the local URL shown in terminal (usually `http://localhost:8501`).

## How to Use

1. Fill patient details in the left panel:
   - Name, age, weight, height
   - Biological sex and activity level
   - Goal and diet type
   - Medical conditions and/or doctor recommendations
2. Click **Generate Diet Plan**.
3. Track live execution progress in the right panel.
4. Review:
   - Clinical summary card (BMI, BMI category, BMR, TDEE)
   - Final structured plan
   - Step-by-step agent outputs
5. Download report as JSON or PDF.

## Screenshots

### 1. Patient Intake Form

![Patient Intake Form](screenshots/1_form.png)

### 2. Live Progress During Agent Execution

![Live Progress](screenshots/2_live_progress.png)

### 3. Generated Clinical Summary and Final Diet Plan

![Final Result](screenshots/3_final_result.png)

### 4. Report Download Options (JSON and PDF)

![Download Options](screenshots/4_download_options.png)

### 5. Terminal Logs

![Terminal Logs](screenshots/5_terminal_logs.png)

## Notes

- This is a decision-support assistant, not a medical diagnosis system.
- Calorie values are estimated from web-search-based sources.
- If `SERPER_API_KEY` is missing, calorie tool falls back to safe numeric defaults.

## Troubleshooting

- If PowerShell blocks activation script:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

- If PDF download is unavailable, ensure dependencies are installed and `fpdf2` is present.

- If API-related failures occur, verify `.env` keys and internet connectivity.
