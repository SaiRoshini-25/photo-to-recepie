# Photo Recipe

Photo Recipe is an AI web app that detects food dishes or ingredients from uploaded images and generates a cooking recipe from the detected items.

## What It Uses

- Frontend: a single HTML/CSS/JavaScript app in `frontend/index.html`
- Backend: FastAPI in `backend/main.py`
- Vision Inference: Groq vision model
- Recipe Generation: Groq language model

## Backend Architecture

The backend is split into small modules:

- `backend/main.py`: FastAPI app and API routes
- `backend/config.py`: environment configuration
- `backend/schemas.py`: request/response data models
- `backend/services/vision_service.py`: Groq image inference
- `backend/services/recipe_service.py`: recipe generation
- `backend/services/groq_client.py`: shared Groq client setup

## Run Locally

From the project root:

```powershell
.\venv\Scripts\activate
pip install -r backend\requirements.txt
cd backend
uvicorn main:app --reload --port 8000
```

Open:

```text
frontend/index.html
```


