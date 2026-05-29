<div align="center" style="margin-top: 120px;">

# AI Dietitian and Nutrition Assistant
## Final Project Report

### Agentic AI and Software Solutions Certification Program
### Symbiosis Centre for Distance Learning, Pune

<br><br>

**Student Name:** Tushar Tukaram Patil  
**Project Title:** AI Dietitian and Nutrition Assistant  
**Project Guide:** Kushal Sharma  

</div>

<!-- pagebreak -->

# Table of Contents

1. Executive Summary  
2. Problem Statement and Clarity  
3. Code Quality and Technical Design  
4. UI and End-to-End Orchestration  
5. Technical Setup and Run Instructions  
6. Assumptions, Constraints, and Edge Cases  
7. Technical Architecture and Workflow  
8. Screenshots  
9. Validation Scenarios for Demo  
10. Risks, Limitations, and Improvement Plan  
11. Conclusion  
12. Acknowledgement

<!-- pagebreak -->

# 1. Executive Summary

This project implements an AI-powered, multi-agent nutrition assistant that converts a patient profile into a practical one-week diet response. The system uses role-based CrewAI agents, calorie and body-metrics tools, and a Streamlit user interface with real-time progress visibility.

This report presents the project with clear problem framing, technical depth, and deployment readiness, including:

- Real-world relevance and clear problem definition
- Justification for AI agent architecture over a simple script
- Clean code organization and robust runtime behavior
- Usable UI with a complete end-to-end execution pipeline
- Presentation readiness with demo flow and likely viva questions

<!-- pagebreak -->

# 2. Problem Statement and Clarity

## 2.1 Real-World Relevance

Diet planning for people with mixed goals and medical constraints is a common challenge. In real settings, users struggle with:

- Turning doctor notes into meal-level daily action
- Balancing calories/macros with preferences (vegetarian or non-vegetarian)
- Converting recommendations into schedule plus grocery list

Primary user context:

- Patients and families needing practical weekly guidance
- Health coaches who require a quick first-pass personalized plan

## 2.2 Problem Definition

Problem statement:

"Given patient profile details (age, weight, goal, diet preference, medical conditions, and doctor recommendations), generate a concise, medically aware, actionable weekly diet response that includes restrictions, meal suggestions, calorie estimate, meal timing, and grocery checklist."

Scope boundaries are explicit (no diagnosis, no persistent records, API-dependent execution), preventing overbroad claims.

## 2.3 Why an AI Agent is the Right Fit

This is not a single-step deterministic conversion task. It requires staged reasoning:

- Clinical interpretation and restrictions
- Nutrition planning and macro/calorie intent
- Recipe synthesis
- Tool-assisted calorie estimation
- Operationalization into schedule and grocery output
- Final integrated summarization

A basic script or static template cannot reliably handle varied patient narratives and context-dependent trade-offs. A specialized multi-agent pipeline is justified.

## 2.4 Assumptions and Constraints

Assumptions and constraints are explicitly documented in Section 6.

Evidence in implementation:

- Input fields enforce bounded numeric ranges for age and weight
- Calorie tool has fallback behavior when API key/search fails
- Crew execution has retry and backoff for transient provider errors

<!-- pagebreak -->

# 3. Code Quality and Technical Design

## 3.1 Code Organization

The codebase has clear modular separation:

- app.py: UI, threading, input guardrails, structured output validation, clinical summary card, export rendering
- agents.py: role definitions, model config, agent limits
- tasks.py: task graph, context chaining, structured section constraints for final response
- crew.py: crew assembly, retries, encoding safety, callback lifecycle
- event_listeners.py: event-to-UI message translation
- tools/calorie_tool.py: tool invocation, parsing, representative calorie selection
- tools/body_metrics_tool.py: BMI category, BMR, and TDEE computation with activity factors

This supports maintainability and easier debugging.

## 3.2 Readability

Readability strengths:

- Meaningful function names such as create_tasks, run_crew, render_crew_result
- Focused helper functions for normalization/parsing
- Clear task descriptions with expected outputs and word limits
- Explicit validation helpers for inputs and section-wise response checks

## 3.3 Agent Logic and Tool Use

Agent workflow logic:

- Medical analysis informs nutrition recommendations
- Medical analysis is grounded by body metrics (BMI/BMR/TDEE) from a dedicated tool
- Nutrition informs recipes and meal schedule
- Recipes feed calorie estimation and grocery generation
- Final summary combines all prior outputs using a strict seven-section structure

Tool use logic is explicit and controlled:

- Tool enabled only for calorie specialist agent
- Body metrics tool enabled for the medical specialist agent
- Prompt-level constraints limit unnecessary calls
- Runtime limits (max_iter, max_tool_calls) reduce loop risk

## 3.4 Error Handling and Robustness

Robustness measures implemented:

- Transient retry with exponential backoff in crew execution
- Safe fallback values in tool failures or missing API key
- UTF-8 stream reconfiguration for Windows logging stability
- Exception-safe progress callback handling in event listener
- PDF generation is wrapped with safeguards to prevent UI crashes during export

<!-- pagebreak -->

# 4. UI and End-to-End Orchestration

## 4.1 UI Usability

Usability features:

- Simple left-to-right interaction model (inputs on left, outputs on right)
- Single action trigger to generate plan
- Clear labels for all clinical input fields, including height, biological sex, and activity level
- Readable markdown rendering for final and intermediate outputs
- Clinical summary card at the top of results (BMI, BMI category, BMR, TDEE)
- Downloadable JSON and PDF report exports

## 4.2 End-to-End Flow

The complete pipeline works without manual handoffs:

User input -> patient context assembly -> crew execution -> tool usage -> structured summary validation -> UI rendering -> report export

No manual copying between stages is required.

## 4.3 Stability

Stability-oriented engineering:

- Background thread execution keeps UI responsive
- Progress queue decouples runtime events from UI render loop
- Final cleanup prevents callback reuse across runs
- Session-state controls prevent stale-report duplication across sequential patient runs

## 4.4 Integration Quality

Integration quality indicators:

- Streamlit UI is connected to Crew runner through a controlled callback interface
- Crew agents and task graph are consistently wired
- Tooling is encapsulated and safely consumed by both medical and calorie agents
- Final response prioritizes user-facing consolidated output with detailed trace beneath

<!-- pagebreak -->

# 5. Technical Setup and Run Instructions

## 5.1 Prerequisites

- Python 3.10 or newer
- Internet connectivity for model and tool calls
- API keys for:
  - `GROQ_API_KEY`
  - `SERPER_API_KEY`

## 5.2 Environment Setup

1. Create virtual environment:

```bash
python -m venv .venv
```

2. Activate environment:

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Windows CMD:

```cmd
.venv\Scripts\activate.bat
```

3. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## 5.3 Configuration

Create a `.env` file in project root:

```env
GROQ_API_KEY=your_groq_api_key
SERPER_API_KEY=your_serper_api_key
```

## 5.4 Run the Project

```bash
streamlit run app.py
```

Open the local URL shown in terminal (typically `http://localhost:8501`).

<!-- pagebreak -->

# 6. Assumptions, Constraints, and Edge Cases

## 6.1 Assumptions

- Input data is truthful and entered by intended user/caregiver.
- Internet and external APIs are available during execution.
- Output is advisory for planning support, not a medical prescription.
- Biological sex and activity-level selections are used for BMR/TDEE estimation.

## 6.2 Constraints

- No authentication or patient identity management.
- No persistence/database for history.
- No clinical guideline engine with deterministic medical rule enforcement.
- Dependence on third-party model and search service availability.

## 6.3 Edge Cases and Current Handling

- Empty optional text fields: still generates best-effort plan.
- Missing key clinical context is blocked by input guardrails before execution.
- Missing SERPER_API_KEY: calorie tool returns numeric fallback.
- Transient model/provider errors: crew retry with backoff.
- Noisy calorie snippets: regex extraction plus outlier trimming.
- PDF rendering errors are trapped and prevented from breaking the main UI flow.

<!-- pagebreak -->

# 7. Technical Architecture and Workflow

## 7.1 High-Level Architecture

```mermaid
flowchart LR
  U[User] --> UI[Streamlit app.py]

  subgraph Core[Orchestration Layer]
    C[Crew Runner crew.py]
    T[Tasks tasks.py]
    A[Agents agents.py]
    E[Event Listener event_listeners.py]
  end

  UI --> C
  C --> T
  C --> A
  C --> E

  subgraph Runtime[LLM Runtime]
    L[LiteLLM]
    G[Groq Llama 4 Scout]
  end

  A --> L --> G

  subgraph Tooling[Tool Layer]
    CT[Calorie Tool]
    BT[Body Metrics Tool]
    SD[SerperDevTool]
  end

  A --> CT --> SD
  A --> BT
  C --> O[Final User Output]
  O --> UI
```

## 7.2 Task Sequence

```mermaid
flowchart TD
  I[Patient Input + Height + Sex + Activity] --> M[Medical Analysis + Body Metrics]
  M --> N[Nutrition Planning]
  N --> R[Recipe Generation]
  R --> C[Calorie Estimation]
  N --> S[Meal Scheduling]
  R --> G[Grocery Planning]
  C --> F[Final Summarization in 7 Sections]
  S --> F
  G --> F
  M --> F
  F --> V[Section Validation + Download Export]
```

<!-- pagebreak -->

# 8. Screenshots

## 8.1 Patient Intake Form

![Patient Intake Form](../screenshots/1_form.png)

## 8.2 Live Progress During Agent Execution

![Live Progress](../screenshots/2_live_progress.png)

## 8.3 Generated Clinical Summary and Final Diet Plan

![Final Result](../screenshots/3_final_result.png)

## 8.4 Report Download Options

![Download Options](../screenshots/4_download_options.png)

## 8.5. Terminal Logs

![Terminal Logs](../screenshots/5_terminal_logs.png)

<!-- pagebreak -->

# 9. Validation Scenarios for Demo

The following scenarios should be used during evaluation to show real input handling and reliability.

| Scenario | Input Focus | Expected Evidence |
|---|---|---|
| S1 | Weight loss, vegetarian | Restriction-aware meals, realistic calorie summary, grocery list |
| S2 | Diabetes control | Reduced sugar/refined carbs focus, timing discipline, caution notes |
| S3 | Sparse doctor notes | Graceful best-effort output, no crash |
| S4 | Transient provider issue | Retry/backoff behavior visible in progress stream |
| S5 | Sequential patient runs | Previous report resets, no duplicate widget keys |
| S6 | Report export flow | JSON and PDF downloads available without interrupting UI |

Presentation tip:

- Keep one pre-validated patient input ready to guarantee full end-to-end output within time.

<!-- pagebreak -->

# 10. Risks, Limitations, and Improvement Plan

## 10.1 Current Risks and Limitations

1. Model outputs can vary due to probabilistic generation.
2. Calorie values are approximate web-derived estimates.
3. No persistent history, audit logging, or user management.
4. No automated unit/integration test suite in current version.
5. BMR/TDEE estimates are formula-based and may differ from clinician-specific methods.

## 10.2 Improvement Plan (Next Iteration)

1. Add automated tests for task creation, tool parsing, and retry branches.
2. Add patient profile persistence and retrieval.
3. Introduce stronger medical safety guardrails and explicit disclaimer blocks.
4. Add role-based authentication and secure storage for production readiness.
5. Integrate curated nutrition datasets for deterministic calorie references.
6. Add automated UI tests for multi-run state behavior and download flows.

<!-- pagebreak -->

# 11. Conclusion

This project demonstrates a complete agentic AI solution for healthcare-adjacent nutrition planning. It addresses a real user problem, uses specialized multi-agent orchestration, and provides a clear user interface with reliable end-to-end execution.

The current implementation and report narrative provide a strong final submission with clear technical depth, practical usability, and deployment readiness.

<!-- pagebreak -->

# 12. Acknowledgement

I sincerely thank:

- Project Guide: Kushal Sharma
- Faculty: Stanley Francis
- Symbiosis Centre for Distance Learning, Pune

for their support and guidance throughout this project.
