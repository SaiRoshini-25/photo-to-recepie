from fastapi import HTTPException
from groq import Groq

from config import settings


def get_groq_client() -> Groq:
    if not settings.groq_api_key:
        raise HTTPException(
            status_code=500,
            detail="Missing GROQ_API_KEY. Add it to backend/.env before running AI features.",
        )

    return Groq(api_key=settings.groq_api_key)
