from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from schemas import RecipeRequest
from services.recipe_service import generate_recipe
from services.vision_service import detect_food, detect_food_multiple


app = FastAPI(title="Photo Recipe API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.post("/detect")
async def detect(file: UploadFile = File(...)) -> dict:
    return await detect_food(file)


@app.post("/detect-multiple")
async def detect_multiple(files: list[UploadFile] = File(...)) -> dict:
    return await detect_food_multiple(files)


@app.post("/generate")
async def generate(req: RecipeRequest) -> dict:
    return generate_recipe(req)
