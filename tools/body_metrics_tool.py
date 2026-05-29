import json
from crewai.tools import tool


_ACTIVITY_FACTORS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}


def calculate_body_metrics(
    *,
    height_cm: float,
    weight_kg: float,
    age: int,
    sex: str,
    activity_level: str,
):
    """Compute BMI/BMR/TDEE and related labels for diet planning."""
    if height_cm <= 0 or weight_kg <= 0 or age <= 0:
        raise ValueError("Height, weight, and age must be positive values.")

    height_m = height_cm / 100.0
    bmi = round(weight_kg / (height_m ** 2), 1)

    normalized_sex = str(sex).strip().lower()
    sex_constant = 5 if normalized_sex == "male" else -161

    # Mifflin-St Jeor BMR estimate.
    bmr = int(round((10 * weight_kg) + (6.25 * height_cm) - (5 * age) + sex_constant))

    normalized_activity = str(activity_level).strip().lower()
    activity_factor = _ACTIVITY_FACTORS.get(normalized_activity, _ACTIVITY_FACTORS["moderate"])
    tdee = int(round(bmr * activity_factor))

    return {
        "bmi": bmi,
        "bmi_category": _bmi_category(bmi),
        "bmr_kcal": bmr,
        "tdee_kcal": tdee,
        "activity_factor": activity_factor,
        "activity_level": normalized_activity,
    }


def _bmi_category(bmi: float) -> str:
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal"
    if bmi < 30:
        return "Overweight"
    return "Obese"


def _parse_tool_input(raw_input):
    if isinstance(raw_input, dict):
        return raw_input

    if isinstance(raw_input, str):
        text = raw_input.strip()
        if not text:
            return {}
        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            return {}

    return {}


@tool("Body Metrics Calculator")
def body_metrics_tool(payload: str | dict) -> str:
    """
    Calculates BMI, BMR, and TDEE.

    Expected payload keys:
    - height_cm
    - weight_kg
    - age
    - sex (male/female)
    - activity_level (sedentary/light/moderate/active/very_active)
    """
    parsed = _parse_tool_input(payload)

    try:
        metrics = calculate_body_metrics(
            height_cm=float(parsed.get("height_cm", 0)),
            weight_kg=float(parsed.get("weight_kg", 0)),
            age=int(parsed.get("age", 0)),
            sex=str(parsed.get("sex", "female")),
            activity_level=str(parsed.get("activity_level", "moderate")),
        )
    except Exception:
        return "Unable to calculate body metrics due to missing or invalid inputs."

    return (
        f"BMI: {metrics['bmi']} ({metrics['bmi_category']}); "
        f"BMR: {metrics['bmr_kcal']} kcal/day; "
        f"TDEE: {metrics['tdee_kcal']} kcal/day"
    )
