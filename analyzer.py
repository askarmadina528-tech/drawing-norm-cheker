
import json
import re
from io import BytesIO

from PIL import Image, ImageOps
from google import genai
from google.genai import types


MODEL_NAME = "gemini-3.8-flash"

NORM_CATALOG_URL = (
    "https://new-shop.ksm.kz/egfntd/ntdgo/kds/"
)

# Документы, обозначения которых найдены в официальном каталоге.
# Применимость и действующую редакцию необходимо сверять
# для каждого конкретного проекта.

NORMS = {
    "residential_single": [
        {
            "code": "СН РК 3.02-02-2023",
            "title": "Проектирование одноквартирных жилых домов",
            "source": "official_catalog",
        }
    ],
    "public": [
        {
            "code": "СН РК 3.02-07-2014",
            "title": "Общественные здания и сооружения",
            "source": "official_catalog",
        }
    ],
    "lighting": [
        {
            "code": "СН РК 2.04-01-2011",
            "title": "Естественное и искусственное освещение",
            "source": "official_catalog",
        }
    ],
    "seismic": [
        {
            "code": "СП РК 2.03-30-2017",
            "title": "Строительство в сейсмических зонах",
            "source": "catalog_reference",
        }
    ],
    "additional": [
        {
            "code": "СН РК 3.06-01-2011",
            "title": "Доступность зданий и сооружений для МГН",
            "source": "verify_current_edition",
        },
        {
            "code": "СН РК 2.02-01",
            "title": "Пожарная безопасность зданий и сооружений",
            "source": "verify_current_edition",
        },
    ],
}


SYSTEM_PROMPT = """
Ты — AI-архитектор PLANWISE AI.
Твоя задача — провести предварительный анализ архитектурного чертежа.

Работай внимательно и профессионально.

ПРОВЕРЯЙ:

1. Архитектурную планировку:
- функциональные зоны;
- состав помещений;
- расположение комнат;
- коридоры;
- двери и окна;
- лестницы;
- площади и размеры, если они читаются.

2. Пожарную безопасность:
- расположение выходов;
- эвакуационные маршруты;
- препятствия на маршрутах;
- лестничные клетки;
- противопожарное разделение, если оно показано.

3. Доступность МГН:
- входы;
- пандусы;
- дверные проёмы;
- доступные маршруты;
- санитарные помещения;
- лифты.

4. Освещение:
- наличие окон;
- расположение окон;
- наличие помещений без видимых окон;
- возможность естественного освещения.

5. Сейсмические условия:
- город строительства;
- наличие исходных инженерных данных;
- конструктивная схема;
- необходимость дополнительного расчёта.

6. Полноту проектной информации.

НОРМАТИВНЫЕ ПРАВИЛА:

- Используй только документы, подходящие для типа здания.
- Не выдумывай номера пунктов.
- Не выдумывай нормативные размеры.
- Не утверждай, что документ действует, если его редакция не подтверждена.
- Если точный пункт неизвестен, напиши:
  "Точный пункт требует сверки".
- Если размер на изображении нечитаемый, не делай вывод о нарушении.
- Если элемент не показан на фрагменте, не утверждай, что его нет во всём здании.
- Не выдавай предварительную оценку за официальную экспертизу.
- Не оценивай несущую способность конструкций по одной картинке.
- Не делай вывод о сейсмической безопасности только по названию города.

СТАТУСЫ:

ok — параметр проверен и соответствует подтверждённому требованию.

error — обнаружено подтверждённое противоречие требованию.

warning — недостаточно данных или требуется дополнительная проверка.

ВАЖНО:
Не ставь error только из-за отсутствия информации.

ВЕРНИ ТОЛЬКО JSON:

{
  "building_type": "Тип здания",
  "summary": "Общее заключение",
  "checks": [
    {
      "norm": "Название документа",
      "clause": "Номер пункта или Точный пункт требует сверки",
      "category": "Категория",
      "zone": "Участок чертежа",
      "status": "ok",
      "comment": "Замечание",
      "evidence": "Что видно на чертеже",
      "fix": "Рекомендация",
      "confidence": "high"
    }
  ],
  "not_assessed": [
    {
      "category": "Категория",
      "reason": "Причина"
    }
  ],
  "missing_data": [
    "Недостающие данные"
  ]
}

Не добавляй markdown и текст вне JSON.
"""


def get_client(api_key: str):
    """
    Создаёт Gemini-клиент только с API-ключом Google AI Studio.
    Не принимает OAuth access token / Bearer token.
    """
    if not isinstance(api_key, str) or not api_key.strip():
        raise ValueError(
            "Не найден GEMINI_API_KEY. Добавь API-ключ из Google AI Studio "
            "в Secrets или переменные окружения."
        )

    key = api_key.strip().strip('"').strip("'")

    if key.lower().startswith("bearer "):
        raise ValueError(
            "В GEMINI_API_KEY передан Bearer/OAuth-токен. "
            "Нужен именно API key из Google AI Studio "
            "(https://aistudio.google.com/app/apikey), без слова Bearer."
        )

    return genai.Client(api_key=key)


def prepare_image(image_bytes: bytes):
    image = Image.open(BytesIO(image_bytes))
    image = ImageOps.exif_transpose(image)
    image = image.convert("RGB")

    image.thumbnail((2048, 2048))

    output = BytesIO()
    image.save(
        output,
        format="JPEG",
        quality=88,
        optimize=True,
    )

    output.seek(0)

    return Image.open(output).copy()


def get_building_norms(building_type: str):
    value = building_type.lower()

    if any(x in value for x in [
        "одноквартир",
        "частный дом",
        "коттедж",
        "индивидуальный",
    ]):
        keys = ["residential_single"]

    elif any(x in value for x in [
        "обществен",
        "павильон",
        "музей",
        "выстав",
        "офис",
        "школ",
        "магазин",
        "кафе",
    ]):
        keys = ["public"]

    elif any(x in value for x in [
        "многоквартир",
        "жилой комплекс",
        "квартирный дом",
    ]):
        # Отдельный документ по многоквартирным домам
        # должен быть подтверждён по актуальному каталогу.
        keys = []

    else:
        keys = []

    keys += ["lighting", "seismic", "additional"]

    result = []

    for key in keys:
        result.extend(NORMS.get(key, []))

    return result


def extract_json(text: str):
    if not text:
        raise ValueError("ИИ вернул пустой ответ.")

    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(
        r"\{.*\}",
        text,
        re.DOTALL,
    )

    if not match:
        raise ValueError("JSON не найден в ответе ИИ.")

    return json.loads(match.group(0))


def calculate_score(checks):
    confirmed = [
        item for item in checks
        if item.get("status") in ("ok", "error")
    ]

    if not confirmed:
        return 0, (
            "Недостаточно подтверждённых проверок "
            "для расчёта соответствия."
        )

    passed = sum(
        item["status"] == "ok"
        for item in confirmed
    )

    failed = sum(
        item["status"] == "error"
        for item in confirmed
    )

    score = round(passed / len(confirmed) * 100)

    note = (
        f"Проверено: {len(confirmed)}. "
        f"Соответствует: {passed}. "
        f"Нарушения: {failed}. "
        "Предварительный показатель."
    )

    return score, note


def normalize_report(data):
    if not isinstance(data, dict):
        raise ValueError("Некорректный формат ответа.")

    checks = data.get("checks", [])

    if not isinstance(checks, list):
        checks = []

    valid_statuses = {
        "ok",
        "error",
        "warning",
    }

    normalized = []

    for item in checks:
        if not isinstance(item, dict):
            continue

        status = str(
            item.get("status", "warning")
        ).lower()

        if status not in valid_statuses:
            status = "warning"

        confidence = str(
            item.get("confidence", "low")
        ).lower()

        if confidence not in ("high", "medium", "low"):
            confidence = "low"

        normalized.append({
            "norm": str(item.get("norm", "Нормативный документ")),
            "clause": str(
                item.get("clause", "Точный пункт требует сверки")
            ),
            "category": str(item.get("category", "Общая проверка")),
            "zone": str(item.get("zone", "Не определено")),
            "status": status,
            "comment": str(item.get("comment", "")),
            "evidence": str(item.get("evidence", "")),
            "fix": str(item.get("fix", "")),
            "confidence": confidence,
        })

    score, score_note = calculate_score(normalized)

    not_assessed = data.get("not_assessed", [])
    missing_data = data.get("missing_data", [])

    if not isinstance(not_assessed, list):
        not_assessed = []

    if not isinstance(missing_data, list):
        missing_data = []

    return {
        "building_type": str(
            data.get("building_type", "Не определено")
        ),
        "summary": str(
            data.get("summary", "Анализ завершён.")
        ),
        "score": score,
        "score_note": score_note,
        "checks": normalized,
        "not_assessed": not_assessed,
        "missing_data": missing_data,
        "norm_catalog": NORM_CATALOG_URL,
    }


def analyze_drawing_bytes(
    image_bytes: bytes,
    api_key: str,
    notes: str = "",
) -> dict:

    try:
        client = get_client(api_key)

        image = prepare_image(image_bytes)

        norms = get_building_norms(notes)

        user_prompt = f"""
Проведи предварительный архитектурный анализ изображения.

ДАННЫЕ ПРОЕКТА:
{notes if notes.strip() else "Не предоставлены."}

НОРМАТИВНЫЕ ДОКУМЕНТЫ ДЛЯ ОРИЕНТИРА:
{json.dumps(norms, ensure_ascii=False, indent=2)}

Учитывай, что список документов не подтверждает их
актуальность или применимость автоматически.

Определи тип здания.
Проведи только те проверки, для которых хватает данных.
Не выдумывай нормативные пункты.
Верни JSON по заданной схеме.
"""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[
                image,
                user_prompt,
            ],
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                temperature=0.1,
            ),
        )

        data = extract_json(response.text)

        return normalize_report(data)

    except Exception as error:
        error_text = str(error)
        lowered = error_text.lower()

        if (
            "access_token_type_unsupported" in lowered
            or "api key not valid" in lowered
            or "unauthenticated" in lowered
            or "401" in lowered
        ):
            error_text = (
                "Gemini не принимает значение GEMINI_API_KEY. "
                "Проверь, что добавлен именно API key из Google AI Studio "
                "(https://aistudio.google.com/app/apikey), а не OAuth access token. "
                "В настройках хостинга имя переменной должно быть GEMINI_API_KEY. "
                "После замены секрета перезапусти или redeploy приложение. "
                f"Ответ Google: {error_text}"
            )

        return {
            "error": f"Ошибка анализа: {error_text}",
            "summary": "",
            "score": 0,
            "checks": [],
            "not_assessed": [],
            "missing_data": [],
        }


def format_report_text(report):
    if "error" in report:
        return report["error"]

    lines = [
        "PLANWISE AI — Анализ чертежа",
        "",
        f"Тип здания: {report.get('building_type')}",
        f"Оценка: {report.get('score')}/100",
        report.get("score_note", ""),
        "",
        report.get("summary", ""),
    ]

    for item in report.get("checks", []):
        lines.extend([
            "",
            f"[{item['status'].upper()}] {item['norm']}",
            f"Пункт: {item['clause']}",
            f"Категория: {item['category']}",
            f"Зона: {item['zone']}",
            f"Замечание: {item['comment']}",
            f"Доказательство: {item['evidence']}",
            f"Рекомендация: {item['fix']}",
        ])

    return "\n".join(lines)
