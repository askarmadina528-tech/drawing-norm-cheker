import os

import streamlit as st
from google import genai
from google.genai import types

MODEL_NAME = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = (
    "Ты — AI-архитектор на сайте Planwise AI. "
    "Отвечай на вопросы по архитектуре, дизайну интерьера, строительным нормам, "
    "масштабам, материалам и смете. Если вопрос не по теме, вежливо скажи, что "
    "специализируешься на архитектуре и строительстве. "
    "Отвечай на том языке, на котором задан вопрос. "
    "Если не уверен в нормативе Казахстана, прямо скажи об этом и посоветуй проверить "
    "актуальные СНиП или СП РК."
)


def get_api_key() -> str | None:
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key
    try:
        return st.secrets.get("GEMINI_API_KEY")
    except Exception:
        return None


def ask_model(history: list[dict], api_key: str) -> str:
    client = genai.Client(api_key=api_key)
    contents = [
        types.Content(
            role="user" if msg["role"] == "user" else "model",
            parts=[types.Part(text=msg["content"])],
        )
        for msg in history
    ]
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.5,
        ),
    )
    return response.text or "Не удалось получить ответ."
