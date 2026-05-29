import litellm
from crewai import Agent
from tools.calorie_tool import calorie_calculator_tool
from tools.body_metrics_tool import body_metrics_tool

# Drop unsupported provider-specific message fields (e.g., cache_breakpoint for Groq).
litellm.drop_params = True
GROQ_MODEL = "groq/meta-llama/llama-4-scout-17b-16e-instruct"

medical_agent = Agent(
    role="Medical Analysis Specialist",
    goal="Analyze patient medical conditions and dietary restrictions",
    backstory="Expert healthcare assistant specialized in nutrition analysis",
    llm=GROQ_MODEL,
    tools=[body_metrics_tool],
    max_retry_limit=3,
    verbose=True
)

nutrition_agent = Agent(
    role="Nutrition Planning Expert",
    goal="Create personalized nutrition plans",
    backstory="Expert dietitian with experience in healthy meal planning",
    llm=GROQ_MODEL,
    max_retry_limit=3,
    verbose=True
)

recipe_agent = Agent(
    role="Healthy Recipe Generator",
    goal="Generate healthy recipes based on patient needs",
    backstory="Professional chef specialized in healthy recipes",
    llm=GROQ_MODEL,
    max_retry_limit=3,
    verbose=True
)

meal_schedule_agent = Agent(
    role="Meal Scheduling Assistant",
    goal="Create meal timings and schedules",
    backstory="Expert meal planning assistant",
    llm=GROQ_MODEL,
    max_retry_limit=3,
    verbose=True
)

grocery_agent = Agent(
    role="Grocery Planning Expert",
    goal="Generate grocery shopping lists",
    backstory="Expert in food inventory and grocery planning",
    llm=GROQ_MODEL,
    max_retry_limit=3,
    verbose=True
)

calorie_agent = Agent(
    role="Calorie Calculation Expert",
    goal="Calculate calories and nutrition values",
    backstory="Expert nutrition calculator",
    llm=GROQ_MODEL,
    tools=[calorie_calculator_tool],
    # Keep loops very tight to prevent repeated tool/LLM retries.
    max_iter=2,
    max_retry_limit=1,
    max_tool_calls=3,
    verbose=True
)

summary_agent = Agent(
    role="Final Diet Plan Summarizer",
    goal="Create one concise, coherent final diet plan in a strict sectioned format from all prior task outputs",
    backstory="Expert clinical documentation assistant for nutrition care plans",
    llm=GROQ_MODEL,
    max_retry_limit=2,
    verbose=True
)