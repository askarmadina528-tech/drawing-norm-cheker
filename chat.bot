import os

import streamlit as st
from groq import Groq

MODEL_NAME = "llama-3.3-70b-versatile"

SYSTEM_PROMPT = (
    "Ты — AI-ассистент проектировщика и архитектора на сайте Planwise.ai. "
    "Отвечай на вопросы по архитектуре, дизайну интерьера, строительным нормам, "
    "масштабам, материалам и смете. Если вопрос не по теме, вежливо скажи, что "
    "специализируешься на архитектуре и строительстве. "
    "Отвечай на том языке, на котором задан вопрос. "
    "Если не уверен в нормативе Казахстана, прямо скажи об этом и посоветуй проверить "
    "актуальные СНиП или СП РК."
)


def get_api_key() -> str | None:
    key = os.getenv("GROQ_API_KEY")
    if key:
        return key
    try:
        return st.secrets.get("GROQ_API_KEY")
    except Exception:
        return None


def ask_model(history: list[dict], api_key: str) -> str:
    client = Groq(api_key=api_key)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + [
        {"role": msg["role"], "content": msg["content"]} for msg in history
    ]
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.5,
    )
    return response.choices[0].message.content or "Не удалось получить ответ."


def render_chat():
    st.header("AI-чат")
    st.caption("Задайте любой вопрос по архитектуре, нормам, материалам или дизайну.")

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    if st.button("Очистить диалог"):
        st.session_state.chat_messages = []
        st.rerun()

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("Напишите вопрос...")
    if prompt:
        api_key = get_api_key()
        if not api_key:
            st.error("GROQ_API_KEY не найден. Добавьте его в Secrets.")
            return

        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Думаю..."):
                try:
                    answer = ask_model(st.session_state.chat_messages[-20:], api_key)
                except Exception as e:
                    answer = f"Ошибка при обращении к модели: {e}"
            st.markdown(answer)

        st.session_state.chat_messages.append({"role": "assistant", "content": answer})
