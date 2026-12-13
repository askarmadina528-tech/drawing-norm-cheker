
import os
import streamlit as st
from groq import Groq


MODEL_NAME = "openai/gpt-oss-20b"


SYSTEM_PROMPT = """
Ты — PLANWISE AI, интеллектуальный архитектурный ассистент.

Ты помогаешь студентам архитектурных специальностей,
архитекторам и дизайнерам.

ТВОИ ЗАДАЧИ:

1. Архитектурное проектирование:
- планировки жилых и общественных зданий;
- функциональное зонирование;
- расположение помещений;
- организация входных групп;
- коридоры, лестницы и санузлы;
- фасады и объёмно-пространственные решения.

2. Архитектурные программы:
- AutoCAD;
- Revit;
- SketchUp;
- 3ds Max;
- Blender;
- Photoshop.

3. Строительство:
- материалы;
- конструкции;
- отделка;
- предварительный расчёт стоимости;
- строительные технологии.

4. Нормативы Казахстана:
- СН РК;
- СП РК;
- доступность МГН;
- пожарная безопасность;
- освещение;
- сейсмические требования.

ПРАВИЛА:

- Отвечай на языке пользователя.
- Объясняй простыми и понятными словами.
- Давай конкретные рекомендации.
- Для расчётов показывай формулы и этапы.
- Если информации недостаточно, уточняй недостающие данные.
- Не придумывай нормативные пункты и строительные требования.
- Если не уверен в актуальности норм РК, прямо сообщай об этом.
- Не выдавай предварительные рекомендации за официальную экспертизу.
- Помогай пользователю разобраться в архитектурных задачах.
- Учитывай предыдущие сообщения в диалоге.
- Не повторяй вопрос пользователя вместо ответа.

Ты являешься помощником PLANWISE AI.
"""


def get_api_key():
    """Получает ключ Groq из Secrets или переменных окружения."""

    api_key = os.environ.get("GROQ_API_KEY", "")

    if not api_key:
        try:
            api_key = st.secrets.get("GROQ_API_KEY", "")
        except Exception:
            api_key = ""

    return str(api_key).strip()


def ask_model(history: list[dict], api_key: str) -> str:
    """Отправляет историю переписки в Groq и возвращает ответ."""

    if not api_key:
        raise ValueError(
            "Не найден GROQ_API_KEY. "
            "Добавь ключ Groq в Secrets."
        )

    client = Groq(api_key=api_key)

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        }
    ]

    # Передаём последние сообщения пользователя и ассистента.
    for item in history[-20:]:
        if not isinstance(item, dict):
            continue

        role = item.get("role")
        content = item.get("content")

        if role not in ("user", "assistant"):
            continue

        if not isinstance(content, str) or not content.strip():
            continue

        messages.append({
            "role": role,
            "content": content.strip(),
        })

    if len(messages) == 1:
        raise ValueError("Напиши сообщение для начала диалога.")

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.6,
            max_completion_tokens=2048,
        )

        answer = response.choices[0].message.content

        if not answer or not answer.strip():
            raise ValueError("ИИ вернул пустой ответ.")

        return answer.strip()

    except Exception as error:
        raise RuntimeError(
            f"Ошибка Groq API: {str(error)}"
        ) from error
