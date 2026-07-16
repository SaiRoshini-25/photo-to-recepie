import base64
import json
import urllib.parse
import urllib.request

from fastapi import HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from config import settings
from services.groq_client import get_groq_client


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
            detail="Vision model response was not valid JSON.",
        ) from exc


def _format_detection_response(items: list[dict], description: str, source: str) -> dict:
    normalized_items = []
    for item in items:
        normalized_items.append(
            {
                "label": str(item.get("label", "food")).strip() or "food",
                "score": float(item.get("score", 0)),
                "x1": float(item.get("x1", 0)),
                "y1": float(item.get("y1", 0)),
                "x2": float(item.get("x2", 0)),
                "y2": float(item.get("y2", 0)),
            }
        )

    low_conf = [item["label"] for item in normalized_items if item["score"] < 0.4]

    return {
        "items": normalized_items,
        "meta": {
            "total_detected": len(normalized_items),
            "low_confidence": low_conf,
            "description": description,
            "source": source,
        },
    }


def _roboflow_detect(image_bytes: bytes) -> dict:
    encoded = base64.b64encode(image_bytes).decode("utf-8")
    model_path = f"{settings.roboflow_model}/{settings.roboflow_version}"
    query = urllib.parse.urlencode(
        {
            "api_key": settings.roboflow_api_key,
            "confidence": settings.roboflow_confidence,
            "overlap": settings.roboflow_overlap,
        }
    )
    url = f"https://detect.roboflow.com/{model_path}?{query}"
    payload = encoded.encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            result = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Roboflow detection request failed.",
        ) from exc

    items = []
    for prediction in result.get("predictions", []):
        width = prediction.get("width", 0)
        height = prediction.get("height", 0)
        center_x = prediction.get("x", 0)
        center_y = prediction.get("y", 0)
        items.append(
            {
                "label": prediction.get("class", "food"),
                "score": float(prediction.get("confidence", 0)),
                "x1": center_x - width / 2,
                "y1": center_y - height / 2,
                "x2": center_x + width / 2,
                "y2": center_y + height / 2,
            }
        )

    description = "Detected with Roboflow computer vision model"
    return _format_detection_response(items, description, "roboflow")


def _groq_vision_detect(image_bytes: bytes, content_type: str) -> dict:
    client = get_groq_client()
    base64_image = base64.b64encode(image_bytes).decode("utf-8")

    response = client.chat.completions.create(
        model=settings.groq_vision_model,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{content_type};base64,{base64_image}"
                        },
                    },
                    {
                        "type": "text",
                        "text": """Analyze this food image carefully.

Identify ALL food items, ingredients, and dishes you can see.

Respond ONLY with valid JSON, no markdown, no extra text:
{
  "items": [
    {"label": "burger", "score": 0.95, "x1": 0, "y1": 0, "x2": 100, "y2": 100}
  ],
  "description": "A juicy beef burger with sesame bun and french fries"
}

Rules:
- score is your confidence from 0.0 to 1.0
- Include dishes, ingredients, sides, and visible prepared foods
- If position is unknown, use 0 for x1,y1,x2,y2
- Be specific: use "chicken breast" instead of only "meat"
""",
                    },
                ],
            }
        ],
        temperature=0.1,
    )

    result = _clean_json_response(response.choices[0].message.content)
    return _format_detection_response(
        result.get("items", []),
        result.get("description", ""),
        "groq_vision",
    )


async def detect_food(file: UploadFile) -> dict:
    image_bytes = await file.read()
    content_type = file.content_type or "image/jpeg"

    if settings.roboflow_enabled:
        return await run_in_threadpool(_roboflow_detect, image_bytes)

    return await run_in_threadpool(_groq_vision_detect, image_bytes, content_type)


async def detect_food_multiple(files: list[UploadFile]) -> dict:
    all_items: dict[str, dict] = {}
    descriptions = []
    sources = set()

    for file in files:
        result = await detect_food(file)
        descriptions.append(result["meta"].get("description", ""))
        sources.add(result["meta"].get("source", "unknown"))

        for item in result.get("items", []):
            label = item["label"]
            if label not in all_items or item["score"] > all_items[label]["score"]:
                all_items[label] = item

    final_items = sorted(all_items.values(), key=lambda item: item["score"], reverse=True)
    low_conf = [item["label"] for item in final_items if item["score"] < 0.4]

    return {
        "items": final_items,
        "meta": {
            "total_detected": len(final_items),
            "low_confidence": low_conf,
            "description": " | ".join(filter(None, descriptions)),
            "source": "+".join(sorted(sources)),
        },
    }
