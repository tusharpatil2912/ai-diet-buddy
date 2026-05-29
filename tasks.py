from crewai import Task
from agents import (
    medical_agent,
    nutrition_agent,
    recipe_agent,
    meal_schedule_agent,
    grocery_agent,
    calorie_agent,
    summary_agent
)

def create_tasks(patient_data):

    medical_task = Task(
        description=f"""
        Analyze the following patient data:

        {patient_data}

        First, use the Body Metrics Calculator tool exactly once using height_cm, weight_kg, age,
        sex, and activity_level from patient data.

        Identify:
        - BMI category implications for diet
        - BMR/TDEE-informed calorie guidance
        - dietary restrictions
        - health risks
        - foods to avoid
        - Keep response concise (max 180 words).
        """,

        expected_output="""
        Detailed medical nutrition analysis with restrictions and recommendations.
        """,

        agent=medical_agent
    )

    nutrition_task = Task(
        description=f"""
        Create a personalized diet plan for:

        {patient_data}

        Include:
        - calorie goals
        - protein goals
        - healthy food recommendations
        - Keep response concise (max 180 words).
        """,

        expected_output="""
        Personalized nutrition plan with calorie and macro recommendations.
        """,

        agent=nutrition_agent,

        context=[medical_task]
    )

    recipe_task = Task(
        description="""
        Generate healthy recipes for the patient.

        Include:
        - breakfast
        - lunch
        - dinner
        - snacks
        - Keep recipes concise and practical (max 220 words total).
        """,

        expected_output="""
        Healthy recipes with ingredients and preparation steps.
        """,

        agent=recipe_agent,

        context=[nutrition_task]
    )

    calorie_task = Task(
        description="""
        Calculate estimated calories for recommended meals.

        Instructions:
        - Use the Calorie Calculator Tool to get calorie information.
        - Keep tool usage minimal and focused.
        - Call the tool at most once per meal and never more than 3 calls total.
        - If any tool call returns 0 or fails, continue with remaining meals without retry loops.
        - Do not re-check already calculated meals.
        - After collecting values, provide final answer directly; do not make extra tool calls.
        - Return meal-wise calories and total daily calories.
        - Keep response concise (max 160 words).
        """,

        expected_output="""
        Calorie breakdown for meals.
        """,

        agent=calorie_agent,

        context=[recipe_task]
    )

    meal_schedule_task = Task(
        description="""
        Create a daily meal timing schedule.
        Keep it concise (max 140 words).
        """,

        expected_output="""
        Complete meal timing schedule.
        """,

        agent=meal_schedule_agent,

        context=[nutrition_task]
    )

    grocery_task = Task(
        description="""
        Generate a grocery shopping list for 1 week.
        Keep it concise and grouped by category (max 140 words).
        """,

        expected_output="""
        Organized grocery shopping list.
        """,

        agent=grocery_agent,

        context=[recipe_task]
    )

    summary_task = Task(
        description="""
        Create the final patient-ready 1-week diet response by summarizing all prior outputs.

        You must output exactly these section headings in this order:
        1) Clinical Summary
        2) Medical Restrictions & Cautions
        3) Nutrition Targets
        4) Meal Plan Highlights
        5) Calorie Summary
        6) Daily Meal Timing
        7) Weekly Grocery Checklist

        Under each heading, provide concise bullet points.
        Ensure all seven sections are present.

        Keep it concise, structured, and actionable.
        Keep final response under 320 words.
        """,

        expected_output="""
        Final integrated weekly diet plan for the patient.
        """,

        agent=summary_agent,

        context=[
            medical_task,
            nutrition_task,
            recipe_task,
            calorie_task,
            meal_schedule_task,
            grocery_task,
        ]
    )

    return [
        medical_task,
        nutrition_task,
        recipe_task,
        calorie_task,
        meal_schedule_task,
        grocery_task,
        summary_task
    ]