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

For local backend testing, change this line in `frontend/index.html`:

```js
const API = "https://photo-recipe-backend.onrender.com";
```

to:

```js
const API = "http://localhost:8000";
```

## Resume-Accurate Description

Developed an AI-based application that classifies food dishes from images and generates corresponding cooking recipes.

- Utilized the Groq Vision API for advanced image analysis to identify food items, ingredients, and prepared dishes from user-uploaded photos.
- Integrated a language model to generate detailed recipes including ingredients, preparation steps, cook time, difficulty, and cooking instructions.
- Implemented a modular FastAPI backend that separates API routes, configuration, model inference, and recipe-generation services for maintainability and scalability.
