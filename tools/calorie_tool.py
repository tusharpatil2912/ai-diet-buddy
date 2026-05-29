import json
import os
import re
from typing import Iterable, List

from crewai.tools import tool
from crewai_tools import SerperDevTool

@tool("Calorie Calculator Tool")
def calorie_calculator_tool(food: str | dict) -> str:
    """
    Fetches calorie details for a food/meal using Serper search results.
    Returns only the estimated calorie number as text (e.g., "415").
    """
    food_text = _normalize_food_input(food)

    if not food_text:
        return "0"

    api_key = os.getenv("SERPER_API_KEY")
    if not api_key:
        return "0"

    search_query = (
        f"{food_text} calories nutrition facts per serving kcal site:myfitnesspal.com OR "
        "site:healthline.com OR site:fatsecret.com OR site:usda.gov"
    )

    try:
        serper_tool = SerperDevTool()
        raw_result = _run_serper_search(serper_tool, search_query)
        texts = _extract_text_blobs(raw_result)
        calories = _extract_calorie_values(texts)
        calories = _trim_outliers(calories)

        if not calories:
            return "0"

        representative = _pick_representative_calorie(calories)
        return str(representative)
    except Exception as exc:  # Defensive guard to avoid crashing agent flow.
        # On any search/parsing issue, return numeric fallback to keep downstream parsing stable.
        _ = exc
        return "0"


def _run_serper_search(serper_tool: SerperDevTool, search_query: str):
    """Support both common SerperDevTool invocation styles across versions."""
    try:
        return serper_tool.run(search_query=search_query)
    except TypeError:
        return serper_tool.run(search_query)


def _normalize_food_input(food: str | dict) -> str:
    """Normalize tool input from either a plain string or a dict payload."""
    if isinstance(food, str):
        return food.strip()

    if isinstance(food, dict):
        # CrewAI/LLM can occasionally send a schema-like dict; prefer description/value text.
        for key in ("food", "description", "value", "query", "text"):
            val = food.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()

    return ""


def _extract_text_blobs(raw_result) -> List[str]:
    """Normalize Serper output (dict/JSON string/free text) into searchable text blobs."""
    if isinstance(raw_result, dict):
        return _collect_strings_from_dict(raw_result)

    if isinstance(raw_result, str):
        cleaned = raw_result.strip()
        if cleaned.startswith(("{", "[")):
            try:
                parsed = json.loads(cleaned)
                if isinstance(parsed, dict):
                    return _collect_strings_from_dict(parsed)
                if isinstance(parsed, list):
                    return [str(item) for item in parsed]
            except json.JSONDecodeError:
                pass
        return [cleaned]

    return [str(raw_result)]


def _collect_strings_from_dict(data: dict) -> List[str]:
    texts: List[str] = []
    interesting_keys = {"title", "snippet", "answer", "description", "content"}

    def walk(value):
        if isinstance(value, dict):
            for key, val in value.items():
                if key in interesting_keys and isinstance(val, str):
                    texts.append(val)
                walk(val)
        elif isinstance(value, list):
            for item in value:
                walk(item)

    walk(data)
    return texts


def _extract_calorie_values(texts: Iterable[str]) -> List[int]:
    calorie_pattern = re.compile(r"\b(\d{1,4}(?:\.\d+)?)\s*(?:kcal|calories|calorie|cal)\b", re.IGNORECASE)
    values: List[int] = []

    for text in texts:
        for match in calorie_pattern.findall(text):
            value = int(float(match))
            # Filters obviously irrelevant values while keeping common serving values.
            if 10 <= value <= 3000:
                values.append(value)

    return values


def _pick_representative_calorie(values: List[int]) -> int:
    # Choose the median for robustness against outliers.
    sorted_vals = sorted(values)
    mid = len(sorted_vals) // 2
    if len(sorted_vals) % 2 == 1:
        return sorted_vals[mid]
    return int((sorted_vals[mid - 1] + sorted_vals[mid]) / 2)


def _trim_outliers(values: List[int]) -> List[int]:
    """Trim extreme values using a simple IQR filter to reduce noisy matches."""
    if len(values) < 5:
        return values

    sorted_vals = sorted(values)
    q1 = sorted_vals[len(sorted_vals) // 4]
    q3 = sorted_vals[(len(sorted_vals) * 3) // 4]
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    trimmed = [v for v in sorted_vals if lower <= v <= upper]
    return trimmed or values