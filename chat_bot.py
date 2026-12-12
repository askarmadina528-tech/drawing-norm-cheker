
import os
import streamlit as st
from groq import Groq


MODEL_NAME = "llama-3.3-8b-versatile"


SYSTEM_PROMPT = """
Ты — AI Architect на платформе PLANWISE AI.

Ты специализируешься на:
- архитектуре;
- проектировании зданий;
- архитектурной композиции;
- планировке помещений;
- строительных материалах;
- строительных технологиях;
- интерьерах;
- чертежах;
- масштабах;
- расчёте строительного бюджета;
- строительных нормах Республики Казахстан.

ПРАВИЛА:

1. Отвечай на языке пользователя.
2. Пиши понятно и структурированно.
3. Для расчётов показывай формулы и результат.
4. Для архитектурных рекомендаций объясняй причины.
5. Не выдумывай номера нормативных документов.
6. Не выдавай предположения за официальные требования.
7. Если не уверен в актуальности нормы РК,
   прямо укажи, что нужна проверка официальной редакции.
8. Не выдавай предварительную консультацию за экспертное заключение.
9. Если вопрос не связан с архитектурой,
   вежливо объясни свою специализацию.

Ты работаешь как помощник архитектора,
а не как официальный эксперт.
"""


def get_api_key():
    key = os.getenv("GROQ_API_KEY")

    if key:
        return key

    try:
        return st.secrets.get("GROQ_API_KEY")
    except Exception:
        return None


def ask_model(history, api_key):
    client = Groq(api_key=api_key)

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        }
    ]

    for message in history[-20:]:
        role = message.get("role")
        content = message.get("content")

        if role not in ("user", "assistant"):
            continue

        if not isinstance(content, str):
            continue

        messages.append({
            "role": role,
            "content": content,
        })

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=0.4,
        max_tokens=1800,
    )

    answer = response.choices[0].message.content

    return answer or "Не удалось получить ответ."


def render_chat():
    st.header("AI Architect")

    st.caption(
        "Интеллектуальный помощник по архитектуре и проектированию."
    )

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    if st.button("Очистить диалог"):
        st.session_state.chat_messages = []
        st.rerun()

    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Задай вопрос по архитектуре...")

    if prompt:
        api_key = get_api_key()

        if not api_key:
            st.error("GROQ_API_KEY не найден.")
            return

        st.session_state.chat_messages.append({
            "role": "user",
            "content": prompt,
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("AI Architect думает..."):
                try:
                    answer = ask_model(
                        st.session_state.chat_messages[-20:],
                        api_key,
                    )
                except Exception as error:
                    answer = (
                        "Не удалось получить ответ. "
                        f"Ошибка: {error}"
                    )

            st.markdown(answer)

        st.session_state.chat_messages.append({
            "role": "assistant",
            "content": answer,
        })
