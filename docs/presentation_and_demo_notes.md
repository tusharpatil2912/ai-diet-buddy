# Presentation and Demonstration Notes

## Presentation Structure

Recommended presentation sequence:

1. Problem and user pain point
2. Why multi-agent design
3. Architecture overview
4. Live demo from input to output
5. Reliability and error-handling behaviors
6. Learnings and next improvements

This sequence creates a complete and easy-to-follow story from motivation to execution and learnings.

## Clarity Points for Viva

Explain the system in plain language:

- One form collects patient context, including height, biological sex, and activity level
- Seven specialist agents execute sequentially
- One tool estimates meal calories and another tool computes BMI/BMR/TDEE
- Final agent merges everything into one user-facing weekly response

Likely viva questions and concise answers:

- Why seven agents and not one?  
  To reduce prompt overload, improve separation of concerns, and make outputs traceable per step.

- How do you prevent unstable tool loops?  
  Task instructions limit tool calls and the calorie agent has max_iter and max_tool_calls constraints.

- What if the model provider fails temporarily?  
  Crew kickoff retries with exponential backoff on transient error patterns.

## Demo Plan

Recommended demo inputs:

- Case A: Weight loss with vegetarian preference
- Case B: Diabetes control with specific doctor notes

During demo, show:

- Live status updates from event listeners
- Final output section and task-by-task trace
- Stable handling when external tool returns sparse data

## Key Design Rationale to Explain

- Sequential process for predictable dependency flow between tasks
- Dedicated final summarizer for deterministic user-facing output
- Defensive parsing and outlier trimming in calorie tool for noisy web results
- Callback cleanup and session-state controls to avoid cross-run UI leakage
