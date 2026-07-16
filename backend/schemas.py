from pydantic import BaseModel


class DetectedItem(BaseModel):
    label: str
    score: float
    x1: float = 0
    y1: float = 0
    x2: float = 0
    y2: float = 0


class RecipeRequest(BaseModel):
    items: list[dict]
    servings: int = 2
    style: str = ""
    dietary: str = ""
