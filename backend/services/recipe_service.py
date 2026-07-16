import json

from fastapi import HTTPException

from schemas import RecipeRequest
from services.groq_client import get_groq_client
from config import settings


def _clean_json_response(raw: str) -> dict:
    raw = raw.strip()
    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    try:
        return json.loads(raw.strip())
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=502,
            detail="Recipe model response was not valid JSON.",
        ) from exc


def generate_recipe(req: RecipeRequest) -> dict:
    client = get_groq_client()
    confirmed = [item for item in req.items if float(item.get("score", 0)) >= 0.4]
    uncertain = [item for item in req.items if float(item.get("score", 0)) < 0.4]

    ingredient_str = ", ".join([str(item.get("label", "food")) for item in confirmed]) or "user ingredients"
    uncertain_str = ", ".join([str(item.get("label", "food")) for item in uncertain]) or "none"

    prompt = f"""You are a professional chef.

The user uploaded a food photo. These items were detected: {ingredient_str}
Uncertain detections (user should verify): {uncertain_str}

INSTRUCTIONS:
- If a dish is detected, provide the recipe to make that dish from scratch.
- If raw ingredients are detected, create a recipe using those ingredients.
- If both are detected, prioritize the dish name.

SERVINGS: {req.servings}
CUISINE STYLE: {req.style or "any cuisine"}
DIETARY RESTRICTIONS: {req.dietary or "none"}

Respond ONLY with valid JSON, no markdown, no extra text:
{{
  "title": "Recipe Name",
  "cuisine": "American",
  "prep_time": "10 minutes",
  "cook_time": "20 minutes",
  "difficulty": "Easy",
  "ingredients": [
    {{"item": "ground beef", "quantity": "200", "unit": "g"}}
  ],
  "steps": [
    {{"step": 1, "instruction": "Season the beef with salt and pepper.", "time": "2 min"}}
  ],
  "dietary_notes": "none",
  "variations": ["Try with chicken patty", "Add extra cheese"],
  "tips": "Toast the buns for extra crunch."
}}"""

    response = client.chat.completions.create(
        model=settings.groq_recipe_model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
    )

    recipe = _clean_json_response(response.choices[0].message.content)

    return {
        "recipe": recipe,
        "metadata": {
            "ingredients_used": [item["label"] for item in confirmed],
            "model": settings.groq_recipe_model,
        },
    }
