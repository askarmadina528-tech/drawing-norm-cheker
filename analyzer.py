import json
from io import BytesIO
from google import genai
from google.genai import types
from PIL import Image


def get_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


KZ_NORMS_CONTEXT = """
- СН РК 3.02-01-2018 / СП РК 3.02-101-2012: ширина общих коридоров (обычно от 1.4 м, при длине свыше 40 м — от 1.6 м), ширина эвакуационных выходов (от 0.8 м, для МГН — от 0.9–1.2 м).
- Санитарные правила РК № ҚР ДСМ-59 / СП РК 3.02-101-2012: инсоляция и естественное освещение жилых и учебных помещений, ориентация по сторонам света.
- СН РК 3.06-01-2011 / СП РК 3.06-101-2012: доступность для МГН (уклоны пандусов до 1:20 или в стесненных условиях 1:12, ширина проемов без порогов от 0.9 м).
- СП РК 2.03-30-2017: строительство в сейсмических районах РК (симметричность конструктивной схемы, антисейсмические швы, этажность для зон 7–10 баллов — Алматы и др.).
- СН РК 2.02-01-2019: эвакуационные пути и выходы, рассредоточение выходов, лестничные клетки.
"""

SYSTEM_PROMPT = f"""
Ты эксперт-архитектор по строительным нормам Республики Казахстан.
Внимательно рассмотри чертеж, план этажа, разрез или эскиз, прочитай оси, размеры, названия помещений, проемы и лестницы.
Проверь решение на соответствие нормам РК:
{KZ_NORMS_CONTEXT}

Верни СТРОГО валидный JSON без markdown-оформления по схеме:
{{
  "summary": "краткое резюме по чертежу",
  "score": 80,
  "checks": [
    {{
      "norm": "код нормы РК",
      "zone": "участок или помещение на чертеже",
      "status": "ok | warning | error",
      "comment": "что замечено на чертеже",
      "fix": "как исправить"
    }}
  ]
}}
"""


def analyze_drawing_bytes(image_bytes: bytes, api_key: str, notes: str = "") -> dict:
    client = get_client(api_key)
    image = Image.open(BytesIO(image_bytes))
    user_prompt = "Проверь этот чертеж по строительным нормам Республики Казахстан."
    if notes.strip():
        user_prompt += f"\nДополнительные вводные: {notes.strip()}"

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=[image, user_prompt],
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )

    try:
        return json.loads(response.text)
    except json.JSONDecodeError:
        return {
            "summary": response.text,
            "score": 0,
            "checks": [],
        }


def format_report_text(report: dict) -> str:
    score = report.get("score", 0)
    summary = report.get("summary", "Нет описания")
    checks = report.get("checks", [])

    lines = [
        "📐 *Экспертиза чертежа по нормам РК*",
        f"📊 *Оценка соответствия:* {score}/100\n",
        f"📝 *Резюме:* {summary}",
    ]

    if checks:
        lines.append("\n*Разбор по пунктам:*")
        for item in checks:
            status = item.get("status", "warning")
            badge = "🟢" if status == "ok" else ("🔴" if status == "error" else "🟡")
            norm = item.get("norm", "Норма РК")
            zone = item.get("zone", "Общий план")
            comment = item.get("comment", "")
            fix = item.get("fix", "")
            lines.append(
                f"\n{badge} *{norm}* — _{zone}_\n"
                f"{comment}\n"
                f"→ *Рекомендация:* {fix}"
            )

    return "\n".join(lines)
