# Photo Recipe

Photo Recipe is an AI web app that detects food dishes or ingredients from uploaded images and generates a cooking recipe from the detected items.

## What It Uses

- Frontend: a single HTML/CSS/JavaScript app in `frontend/index.html`
- Backend: FastAPI in `backend/main.py`
- Computer vision inference: Roboflow object detection when Roboflow environment variables are configured
- Fallback vision inference: Groq vision model when Roboflow is not configured
- Recipe generation: Groq language model

## Backend Architecture

The backend is split into small modules:

- `backend/main.py`: FastAPI app and API routes
- `backend/config.py`: environment configuration
- `backend/schemas.py`: request/response data models
- `backend/services/vision_service.py`: Roboflow/Groq image inference
- `backend/services/recipe_service.py`: recipe generation
- `backend/services/groq_client.py`: shared Groq client setup

## Roboflow Setup

To make the Roboflow model path active:

1. Create a Roboflow project for food dish detection.
2. Upload and label dish images such as pizza, burger, sandwich, fries, pasta, and other classes you need.
3. Train a Roboflow object detection model.
4. Deploy the trained model from Roboflow.
5. Copy `backend/.env.example` to `backend/.env`.
6. Fill in:

```env
ROBOFLOW_API_KEY=your_roboflow_api_key
ROBOFLOW_MODEL=your-roboflow-model-slug
ROBOFLOW_VERSION=1
```

When those values are present, `/detect` and `/detect-multiple` use Roboflow. If they are missing, the app falls back to Groq vision inference.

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

- Integrated Roboflow object detection inference for deployed food dish models, with support for classes such as pizza, burgers, and sandwiches.
- Added Groq vision fallback for image analysis when Roboflow deployment settings are not configured.
- Integrated a language model to generate detailed recipes including ingredients, preparation steps, cook time, difficulty, and cooking instructions.
- Implemented a modular FastAPI backend that separates API routes, configuration, model inference, and recipe-generation services for maintainability and scalability.
