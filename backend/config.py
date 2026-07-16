import os

from dotenv import load_dotenv


load_dotenv()


class Settings:
    groq_api_key: str | None = os.getenv("GROQ_API_KEY")
    groq_vision_model: str = os.getenv(
        "GROQ_VISION_MODEL",
        "meta-llama/llama-4-scout-17b-16e-instruct",
    )
    groq_recipe_model: str = os.getenv(
        "GROQ_RECIPE_MODEL",
        os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
    )

    roboflow_api_key: str | None = os.getenv("ROBOFLOW_API_KEY")
    roboflow_model: str | None = os.getenv("ROBOFLOW_MODEL")
    roboflow_version: str | None = os.getenv("ROBOFLOW_VERSION")
    roboflow_confidence: int = int(os.getenv("ROBOFLOW_CONFIDENCE", "35"))
    roboflow_overlap: int = int(os.getenv("ROBOFLOW_OVERLAP", "30"))

    @property
    def roboflow_enabled(self) -> bool:
        return all([self.roboflow_api_key, self.roboflow_model, self.roboflow_version])


settings = Settings()
