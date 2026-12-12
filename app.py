
import os
import streamlit as st
import pandas as pd

from analyzer import analyze_drawing_bytes
from chat_bot import ask_model, get_api_key as get_groq_key

st.set_page_config(
    page_title="PLANWISE AI",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------- CONFIG ----------------

LANGS = {
    "Русский": "ru",
    "Қазақша": "kk",
    "English": "en",
}

T = {
    "ru": {
        "dashboard": "Главная",
        "projects": "Проекты",
        "analysis": "Проверка норм РК",
        "assistant": "AI Architect",
        "budget": "Бюджет и смета",
        "scale": "Масштабы",
        "analytics": "Аналитика",
        "settings": "Настройки",
        "welcome": "Твоя архитектурная рабочая среда",
        "subtitle": "Проектируй, анализируй и рассчитывай в одном месте.",
        "projects_count": "Проекты",
        "analyses": "Проверки",
        "budget_total": "Бюджет",
        "tools": "Инструменты",
        "upload": "Загрузи чертёж",
        "city": "Город строительства",
        "building": "Тип здания",
        "notes": "Дополнительная информация",
        "analyze": "Начать анализ",
        "result": "Результаты анализа",
        "length": "Длина комнаты (м)",
        "width": "Ширина комнаты (м)",
        "height": "Высота потолка (м)",
        "openings": "Площадь проёмов (м²)",
        "waste": "Запас (%)",
        "price": "Стоимость за единицу (₸)",
        "currency": "₸",
        "ask": "Напиши свой вопрос",
        "send": "Отправить",
        "clear": "Очистить диалог",
        "save_project": "Создать проект",
        "project_name": "Название проекта",
        "project_type": "Тип проекта",
        "budget_input": "Планируемый бюджет (₸)",
        "calculate": "Рассчитать",
    },
    "kk": {
        "dashboard": "Басты бет",
        "projects": "Жобалар",
        "analysis": "ҚР нормаларын тексеру",
        "assistant": "AI Architect",
        "budget": "Бюджет және смета",
        "scale": "Масштабтар",
        "analytics": "Аналитика",
        "settings": "Баптаулар",
        "welcome": "Сәулеттік жұмыс кеңістігің",
        "subtitle": "Жобала, талда және есепте.",
        "projects_count": "Жобалар",
        "analyses": "Тексерулер",
        "budget_total": "Бюджет",
        "tools": "Құралдар",
        "upload": "Сызбаны жүкте",
        "city": "Құрылыс қаласы",
        "building": "Ғимарат түрі",
        "notes": "Қосымша ақпарат",
        "analyze": "Талдауды бастау",
        "result": "Талдау нәтижесі",
        "length": "Бөлме ұзындығы (м)",
        "width": "Бөлме ені (м)",
        "height": "Төбе биіктігі (м)",
        "openings": "Ойықтар ауданы (м²)",
        "waste": "Қор (%)",
        "price": "Бірлік бағасы (₸)",
        "currency": "₸",
        "ask": "Сұрағыңды жаз",
        "send": "Жіберу",
        "clear": "Диалогты тазалау",
        "save_project": "Жоба құру",
        "project_name": "Жоба атауы",
        "project_type": "Жоба түрі",
        "budget_input": "Жоспарланған бюджет (₸)",
        "calculate": "Есептеу",
    },
    "en": {
        "dashboard": "Dashboard",
        "projects": "Projects",
        "analysis": "KZ Code Check",
        "assistant": "AI Architect",
        "budget": "Budget & Cost",
        "scale": "Scale Converter",
        "analytics": "Analytics",
        "settings": "Settings",
        "welcome": "Your architectural workspace",
        "subtitle": "Design, analyze and calculate in one place.",
        "projects_count": "Projects",
        "analyses": "Analyses",
        "budget_total": "Budget",
        "tools": "Tools",
        "upload": "Upload drawing",
        "city": "Construction city",
        "building": "Building type",
        "notes": "Additional information",
        "analyze": "Start analysis",
        "result": "Analysis results",
        "length": "Room length (m)",
        "width": "Room width (m)",
        "height": "Ceiling height (m)",
        "openings": "Openings area (m²)",
        "waste": "Waste (%)",
        "price": "Unit price (₸)",
        "currency": "₸",
        "ask": "Ask your question",
        "send": "Send",
        "clear": "Clear chat",
        "save_project": "Create project",
        "project_name": "Project name",
        "project_type": "Project type",
        "budget_input": "Planned budget (₸)",
        "calculate": "Calculate",
    },
}

if "language" not in st.session_state:
    st.session_state.language = "ru"

if "page" not in st.session_state:
    st.session_state.page = "dashboard"

if "projects" not in st.session_state:
    st.session_state.projects = []

if "reports" not in st.session_state:
    st.session_state.reports = []

if "chat" not in st.session_state:
    st.session_state.chat = []

if "total_budget" not in st.session_state:
    st.session_state.total_budget = 0

lang = st.session_state.language
tr = T[lang]

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: #0B1020;
    color: #F1F5F9;
}
header[data-testid="stHeader"] {
    background: transparent;
}
section[data-testid="stSidebar"] {
    background: #11182A;
    border-right: 1px solid #26334D;
}
section[data-testid="stSidebar"] * {
    color: #E2E8F0;
}
.block-container {
    padding-top: 2rem;
    max-width: 1500px;
}
h1, h2, h3 {
    color: #F8FAFC !important;
}
p, label, span {
    color: #CBD5E1;
}
div[data-testid="stMetric"] {
    background: #151F34;
    border: 1px solid #293752;
    padding: 20px;
    border-radius: 16px;
}
div[data-testid="stMetricValue"] {
    color: #A5B4FC;
}
div[data-testid="stMetricLabel"] {
    color: #94A3B8;
}
.stButton button {
    background: #6657D9;
    color: white;
    border: none;
    border-radius: 10px;
    min-height: 42px;
    font-weight: 600;
}
.stButton button:hover {
    background: #8174EF;
    color: white;
    border: none;
}
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
div[data-testid="stTextArea"] textarea {
    background: #151F34;
    color: white;
    border: 1px solid #35445F;
    border-radius: 9px;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background: #151F34;
    color: white;
    border-color: #35445F;
}
.card {
    background: #151F34;
    border: 1px solid #293752;
    border-radius: 16px;
    padding: 22px;
    min-height: 130px;
    margin-bottom: 12px;
}
.card-label {
    color: #94A3B8;
    font-size: 14px;
}
.card-value {
    color: #A5B4FC;
    font-size: 29px;
    font-weight: 800;
    margin-top: 10px;
}
.hero {
    background: linear-gradient(120deg, #252C50, #171F38);
    border: 1px solid #39466B;
    border-radius: 20px;
    padding: 35px;
    margin-bottom: 25px;
}
.hero h1 {
    font-size: 32px;
}
div[data-testid="stExpander"] {
    background: #151F34;
    border: 1px solid #293752;
    border-radius: 12px;
}
hr {
    border-color: #293752;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

PAGES = {
    "dashboard": tr["dashboard"],
    "projects": tr["projects"],
    "analysis": tr["analysis"],
    "assistant": tr["assistant"],
    "budget": tr["budget"],
    "scale": tr["scale"],
    "analytics": tr["analytics"],
    "settings": tr["settings"],
}

with st.sidebar:
    st.markdown("## 📐 PLANWISE AI")
    st.caption("ARCHITECTURE WORKSPACE")
    st.divider()

    for key, title in PAGES.items():
        if st.button(
            title,
            key=f"nav_{key}",
            use_container_width=True,
            type="primary" if st.session_state.page == key else "secondary",
        ):
            st.session_state.page = key
            st.rerun()

    st.divider()

    selected_language = st.selectbox(
        "Language / Язык / Тіл",
        list(LANGS.keys()),
        index=list(LANGS.values()).index(lang),
    )

    if LANGS[selected_language] != lang:
        st.session_state.language = LANGS[selected_language]
        st.rerun()

    st.caption("PLANWISE AI • 2026")


page = st.session_state.page


def section_title(title, description=None):
    st.title(title)
    if description:
        st.caption(description)


def show_report(report):
    if "error" in report:
        st.error(report["error"])
        return

    st.subheader(tr["result"])

    score = report.get("score", 0)
    st.metric("Предварительное соответствие", f"{score}/100")

    st.progress(max(0, min(100, score)) / 100)

    st.info(report.get("summary", ""))

    st.caption(report.get("score_note", ""))

    for item in report.get("checks", []):
        status = item.get("status", "warning")
        icon = {
            "ok": "🟢",
            "error": "🔴",
            "warning": "🟡",
        }.get(status, "🟡")

        with st.expander(
            f"{icon} {item.get('norm')} · {item.get('zone')}"
        ):
            st.write("**Категория:**", item.get("category"))
            st.write("**Пункт:**", item.get("clause"))
            st.write("**Статус:**", status)
            st.write("**Замечание:**", item.get("comment"))
            st.write("**Доказательство:**", item.get("evidence"))
            st.write("**Рекомендация:**", item.get("fix"))
            st.caption(
                "Уверенность: " + item.get("confidence", "low")
            )

    if report.get("not_assessed"):
        st.subheader("Не удалось проверить")
        for item in report["not_assessed"]:
            if isinstance(item, dict):
                st.warning(
                    f"{item.get('category')}: {item.get('reason')}"
                )

    if report.get("missing_data"):
        st.subheader("Недостающие данные")
        for item in report["missing_data"]:
            st.write("•", item)

    st.caption(
        "Предварительный анализ ИИ. Не заменяет профессиональную "
        "экспертизу проектной документации."
    )


# ---------------- DASHBOARD ----------------

if page == "dashboard":

    st.markdown(
        f"""
        <div class="hero">
            <h1>{tr['welcome']}</h1>
            <p>{tr['subtitle']}</p>
            <p>PLANWISE AI / ARCHITECTURE TECHNOLOGY</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(tr["projects_count"], len(st.session_state.projects))
    c2.metric(tr["analyses"], len(st.session_state.reports))
    c3.metric(
        tr["budget_total"],
        f"{st.session_state.total_budget:,.0f} ₸".replace(",", " ")
    )

    st.subheader(tr["tools"])

    tools = [
        ("📁", tr["projects"], "projects"),
        ("📐", tr["analysis"], "analysis"),
        ("🤖", tr["assistant"], "assistant"),
        ("💰", tr["budget"], "budget"),
        ("📏", tr["scale"], "scale"),
        ("📊", tr["analytics"], "analytics"),
    ]

    cols = st.columns(3)

    for col, (icon, title, target) in zip(cols * 2, tools):
        with col:
            st.markdown(
                f"""
                <div class="card">
                    <h2>{icon}</h2>
                    <h3>{title}</h3>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button(
                "Открыть" if lang == "ru" else (
                    "Ашу" if lang == "kk" else "Open"
                ),
                key=f"tool_{target}",
                use_container_width=True,
            ):
                st.session_state.page = target
                st.rerun()

    if st.session_state.reports:
        st.subheader("Последние проверки")
        for report in reversed(st.session_state.reports[-3:]):
            st.write(
                f"📐 {report.get('building_type', 'Объект')} · "
                f"{report.get('score', 0)}/100"
            )


# ---------------- PROJECTS ----------------

elif page == "projects":

    section_title(
        tr["projects"],
        "Создавай и отслеживай архитектурные проекты."
    )

    with st.form("project_form"):
        name = st.text_input(tr["project_name"])
        project_type = st.selectbox(
            tr["project_type"],
            [
                "Жилой дом",
                "Многоквартирный дом",
                "Общественное здание",
                "Выставочный павильон",
                "Другое",
            ],
        )
        budget = st.number_input(
            tr["budget_input"],
            min_value=0,
            value=0,
            step=100000,
        )

        submitted = st.form_submit_button(tr["save_project"])

    if submitted:
        if name.strip():
            st.session_state.projects.append({
                "name": name.strip(),
                "type": project_type,
                "budget": budget,
            })
            st.session_state.total_budget += budget
            st.success("Проект создан!")
            st.rerun()
        else:
            st.warning("Введи название проекта.")

    st.divider()

    if not st.session_state.projects:
        st.info("Пока нет проектов.")
    else:
        for i, project in enumerate(st.session_state.projects):
            with st.expander(project["name"]):
                st.write("Тип:", project["type"])
                st.write(
                    "Бюджет:",
                    f"{project['budget']:,.0f} ₸".replace(",", " ")
                )

                if st.button("Удалить", key=f"delete_project_{i}"):
                    st.session_state.total_budget -= project["budget"]
                    st.session_state.projects.pop(i)
                    st.rerun()


# ---------------- DRAWING ANALYSIS ----------------

elif page == "analysis":

    section_title(
        tr["analysis"],
        "Предварительный AI-анализ архитектурных чертежей."
    )

    uploaded = st.file_uploader(
        tr["upload"],
        type=["png", "jpg", "jpeg", "webp"],
    )

    if uploaded:
        st.image(uploaded, caption="Загруженный чертёж", use_container_width=True)

    building_type = st.selectbox(
        tr["building"],
        [
            "Одноквартирный жилой дом",
            "Многоквартирный жилой дом",
            "Общественное здание",
            "Выставочный павильон",
            "Школа",
            "Офис",
            "Другое",
        ],
    )

    city = st.selectbox(
        tr["city"],
        [
            "Алматы",
            "Астана",
            "Шымкент",
            "Караганда",
            "Актобе",
            "Усть-Каменогорск",
            "Атырау",
            "Тараз",
            "Другой город",
        ],
    )

    notes = st.text_area(
        tr["notes"],
        placeholder="Этажность, площадь, назначение, размеры..."
    )

    if st.button(tr["analyze"], type="primary"):
        if uploaded is None:
            st.warning("Сначала загрузи чертёж.")
        else:
            key = os.getenv("GEMINI_API_KEY")

            try:
                key = key or st.secrets.get("GEMINI_API_KEY")
            except Exception:
                pass

            if not key:
                st.error("Не найден GEMINI_API_KEY.")
            else:
                full_notes = (
                    f"Тип здания: {building_type}. "
                    f"Город: {city}. "
                    f"Язык: {lang}. "
                    f"Дополнительные данные: {notes}"
                )

                with st.spinner("Gemini анализирует чертёж..."):
                    report = analyze_drawing_bytes(
                        uploaded.getvalue(),
                        api_key=key,
                        notes=full_notes,
                    )

                if "error" not in report:
                    st.session_state.reports.append(report)

                show_report(report)


# ---------------- AI ARCHITECT ----------------

elif page == "assistant":

    section_title(
        tr["assistant"],
        "AI-помощник по архитектуре, проектированию и строительству."
    )

    if st.button(tr["clear"]):
        st.session_state.chat = []
        st.rerun()

    for message in st.session_state.chat:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input(tr["ask"])

    if prompt:
        key = get_groq_key()

        if not key:
            st.error("Не найден GROQ_API_KEY.")
        else:
            st.session_state.chat.append({
                "role": "user",
                "content": prompt,
            })

            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                with st.spinner("AI Architect думает..."):
                    try:
                        answer = ask_model(
                            st.session_state.chat[-20:],
                            key,
                        )
                    except Exception as e:
                        answer = f"Ошибка: {e}"

                st.markdown(answer)

            st.session_state.chat.append({
                "role": "assistant",
                "content": answer,
            })


# ---------------- BUDGET ----------------

elif page == "budget":

    section_title(
        tr["budget"],
        "Расчёт количества материалов и стоимости строительства."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        length = st.number_input(tr["length"], 0.1, value=5.0)
    with c2:
        width = st.number_input(tr["width"], 0.1, value=4.0)
    with c3:
        height = st.number_input(tr["height"], 0.5, value=2.8)

    c1, c2, c3 = st.columns(3)

    with c1:
        openings = st.number_input(tr["openings"], 0.0, value=3.5)
    with c2:
        waste = st.number_input(tr["waste"], 0.0, 50.0, 10.0)
    with c3:
        budget = st.number_input(
            tr["budget_input"], 0, value=5000000, step=100000
        )

    floor = length * width
    perimeter = 2 * (length + width)
    walls = max(0, perimeter * height - openings)
    factor = 1 + waste / 100

    st.subheader("Параметры помещения")

    a, b, c = st.columns(3)
    a.metric("Площадь пола", f"{floor:.2f} м²")
    b.metric("Периметр", f"{perimeter:.2f} м")
    c.metric("Площадь стен", f"{walls:.2f} м²")

    prices = {
        "Ламинат": (floor, 6500),
        "Подложка": (floor, 650),
        "Плинтус": (perimeter, 1400),
        "Шпаклёвка": (walls, 1200),
        "Краска стен": (walls, 1800),
        "Краска потолка": (floor, 1600),
    }

    rows = []

    for name, (quantity, price) in prices.items():
        rows.append({
            "Материал": name,
            "Количество с запасом": round(quantity * factor, 2),
            "Цена за единицу": price,
        })

    df = pd.DataFrame(rows)

    edited = st.data_editor(
        df,
        use_container_width=True,
        hide_index=True,
        disabled=["Материал", "Количество с запасом"],
    )

    total = sum(
        row["Количество с запасом"] * row["Цена за единицу"]
        for _, row in edited.iterrows()
    )

    st.metric(
        "Итоговая стоимость",
        f"{total:,.0f} ₸".replace(",", " ")
    )

    difference = budget - total

    if difference >= 0:
        st.success(
            f"В пределах бюджета. Остаток: {difference:,.0f} ₸".replace(",", " ")
        )
    else:
        st.error(
            f"Превышение бюджета: {-difference:,.0f} ₸".replace(",", " ")
        )

    st.caption(
        "Это ориентировочный расчёт выбранных материалов. "
        "Он не включает стоимость всех строительных работ, "
        "конструкций, инженерных систем и оборудования."
    )


# ---------------- SCALE CONVERTER ----------------

elif page == "scale":

    section_title(
        tr["scale"],
        "Перевод размеров между архитектурными масштабами."
    )

    scales = [1, 10, 20, 50, 100, 200, 500, 1000]

    c1, c2 = st.columns(2)

    with c1:
        n_from = st.selectbox(
            "Исходный масштаб 1:N",
            scales,
            index=scales.index(50),
        )

    with c2:
        n_to = st.selectbox(
            "Целевой масштаб 1:M",
            scales,
            index=scales.index(100),
        )

    value = st.number_input(
        "Размер на чертеже",
        min_value=0.0,
        value=120.0,
    )

    unit = st.selectbox("Единица измерения", ["мм", "см"])

    input_mm = value * 10 if unit == "см" else value

    real_mm = input_mm * n_from
    result_mm = real_mm / n_to

    c1, c2, c3 = st.columns(3)

    c1.metric("Реальный размер", f"{real_mm / 1000:.3f} м")
    c2.metric("Новый размер", f"{result_mm:.2f} мм")
    c3.metric("В сантиметрах", f"{result_mm / 10:.2f} см")


# ---------------- ANALYTICS ----------------

elif page == "analytics":

    section_title(
        tr["analytics"],
        "Статистика твоих проектов и проверок."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Всего проектов", len(st.session_state.projects))
    c2.metric("Всего анализов", len(st.session_state.reports))

    scores = [
        r["score"] for r in st.session_state.reports
        if "score" in r
    ]

    average = sum(scores) / len(scores) if scores else 0

    c3.metric("Средняя оценка", f"{average:.1f}/100")

    if scores:
        st.subheader("Результаты проверок")
        chart = pd.DataFrame({
            "Проверка": list(range(1, len(scores) + 1)),
            "Соответствие": scores,
        }).set_index("Проверка")

        st.line_chart(chart)

    if st.session_state.projects:
        st.subheader("Бюджеты проектов")

        project_df = pd.DataFrame(
            st.session_state.projects
        )

        st.bar_chart(
            project_df.set_index("name")["budget"]
        )


# ---------------- SETTINGS ----------------

elif page == "settings":

    section_title(
        tr["settings"],
        "Настройки PLANWISE AI."
    )

    st.write("Версия: 2.0")
    st.write("AI Drawing Analysis: Gemini")
    st.write("AI Architect: Groq")

    st.info(
        "История проектов, проверок и чатов этой версии "
        "хранится в текущей сессии. Для постоянного хранения "
        "нужно подключить базу данных."
    )

    st.markdown(
        "[Официальный каталог нормативных документов РК]"
        "(https://new-shop.ksm.kz/egfntd/ntdgo/kds/)"
    )
