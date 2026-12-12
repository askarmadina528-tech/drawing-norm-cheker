import os
import html
import math
import streamlit as st
import pandas as pd

from analyzer import analyze_drawing_bytes
from chat_bot import ask_model, get_api_key as get_groq_key


# =========================================================
# CONFIG
# =========================================================

st.set_page_config(
    page_title="OMNIBUILD OS | PLANWISE AI",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# TRANSLATIONS
# =========================================================

LANGUAGES = {
    "Русский": "ru",
    "Қазақша": "kk",
    "English": "en",
}

TRANSLATIONS = {
    "ru": {
        "dashboard": "Главная",
        "projects": "Мои проекты",
        "analysis": "Анализ чертежа",
        "assistant": "AI Architect",
        "budget": "Управление бюджетом",
        "scale": "Конвертер масштаба",
        "analytics": "Аналитика",
        "settings": "Настройки",
        "navigation": "НАВИГАЦИЯ",
        "workspace": "РАБОЧЕЕ ПРОСТРАНСТВО",
        "welcome": "Архитектура начинается здесь",
        "subtitle": "Твоя цифровая среда для проектирования, анализа и управления архитектурными проектами.",
        "projects_count": "Всего проектов",
        "reports_count": "Проверено чертежей",
        "budget_total": "Общий бюджет",
        "tools": "Инструменты",
        "recent": "Последние проекты",
        "no_projects": "Пока нет проектов. Создай первый проект.",
        "create_project": "Создать проект",
        "project_name": "Название проекта",
        "project_type": "Тип объекта",
        "project_budget": "Бюджет проекта, ₸",
        "save_project": "Сохранить проект",
        "delete": "Удалить",
        "upload": "Загрузи чертёж",
        "building_type": "Тип здания",
        "city": "Город",
        "notes": "Дополнительная информация",
        "start_analysis": "Начать анализ",
        "analysis_result": "Результат анализа",
        "assistant_intro": "Привет! Я AI Architect. Помогу с планировкой, функциональным зонированием, архитектурными решениями и проектированием.",
        "clear_chat": "Очистить чат",
        "ask": "Напиши свой вопрос...",
        "budget_title": "Расчёт строительного бюджета",
        "length": "Длина помещения, м",
        "width": "Ширина помещения, м",
        "height": "Высота стен, м",
        "openings": "Площадь окон и дверей, м²",
        "waste": "Запас материала, %",
        "budget_limit": "Твой бюджет, ₸",
        "calculate": "Рассчитать",
        "scale_title": "Перевод размеров в масштаб",
        "real_scale": "Исходный масштаб",
        "target_scale": "Новый масштаб",
        "dimension": "Размер на чертеже",
        "unit": "Единица измерения",
        "convert": "Перевести",
        "result": "Результат",
        "analytics_title": "Статистика рабочего пространства",
        "settings_title": "Настройки приложения",
        "language": "Язык интерфейса",
        "about": "О проекте",
        "version": "Версия",
        "disclaimer": "Результаты AI носят информационный характер. Проверяй проектные решения перед использованием в рабочей документации.",
    },
    "kk": {
        "dashboard": "Басты бет",
        "projects": "Менің жобаларым",
        "analysis": "Сызбаны талдау",
        "assistant": "AI Architect",
        "budget": "Бюджетті басқару",
        "scale": "Масштаб конвертері",
        "analytics": "Аналитика",
        "settings": "Баптаулар",
        "navigation": "НАВИГАЦИЯ",
        "workspace": "ЖҰМЫС КЕҢІСТІГІ",
        "welcome": "Сәулет осы жерден басталады",
        "subtitle": "Жобалау, талдау және сәулеттік жобаларды басқаруға арналған цифрлық орта.",
        "projects_count": "Жобалар саны",
        "reports_count": "Тексерілген сызбалар",
        "budget_total": "Жалпы бюджет",
        "tools": "Құралдар",
        "recent": "Соңғы жобалар",
        "no_projects": "Әзірге жобалар жоқ. Алғашқы жобаңызды жасаңыз.",
        "create_project": "Жоба жасау",
        "project_name": "Жоба атауы",
        "project_type": "Ғимарат түрі",
        "project_budget": "Жоба бюджеті, ₸",
        "save_project": "Жобаны сақтау",
        "delete": "Жою",
        "upload": "Сызбаны жүктеу",
        "building_type": "Ғимарат түрі",
        "city": "Қала",
        "notes": "Қосымша ақпарат",
        "start_analysis": "Талдауды бастау",
        "analysis_result": "Талдау нәтижесі",
        "assistant_intro": "Сәлем! Мен AI Architect. Жоспарлау, функционалдық аймақтарға бөлу және сәулеттік шешімдер бойынша көмектесемін.",
        "clear_chat": "Чатты тазалау",
        "ask": "Сұрағыңызды жазыңыз...",
        "budget_title": "Құрылыс бюджетін есептеу",
        "length": "Бөлме ұзындығы, м",
        "width": "Бөлме ені, м",
        "height": "Қабырға биіктігі, м",
        "openings": "Терезе мен есік ауданы, м²",
        "waste": "Материал қоры, %",
        "budget_limit": "Сіздің бюджетіңіз, ₸",
        "calculate": "Есептеу",
        "scale_title": "Масштабтағы өлшемдерді аудару",
        "real_scale": "Бастапқы масштаб",
        "target_scale": "Жаңа масштаб",
        "dimension": "Сызбадағы өлшем",
        "unit": "Өлшем бірлігі",
        "convert": "Аудару",
        "result": "Нәтиже",
        "analytics_title": "Жұмыс кеңістігінің статистикасы",
        "settings_title": "Қолданба баптаулары",
        "language": "Интерфейс тілі",
        "about": "Жоба туралы",
        "version": "Нұсқа",
        "disclaimer": "AI нәтижелері ақпараттық сипатта. Жобалық шешімдерді жұмыс құжаттамасында қолданар алдында тексеріңіз.",
    },
    "en": {
        "dashboard": "Dashboard",
        "projects": "My Projects",
        "analysis": "Drawing Analysis",
        "assistant": "AI Architect",
        "budget": "Cost Management",
        "scale": "Scale Converter",
        "analytics": "Analytics",
        "settings": "Settings",
        "navigation": "NAVIGATION",
        "workspace": "WORKSPACE",
        "welcome": "Architecture starts here",
        "subtitle": "Your digital workspace for architectural design, analysis and project management.",
        "projects_count": "Total projects",
        "reports_count": "Drawings analyzed",
        "budget_total": "Total budget",
        "tools": "Tools",
        "recent": "Recent projects",
        "no_projects": "No projects yet. Create your first project.",
        "create_project": "Create project",
        "project_name": "Project name",
        "project_type": "Building type",
        "project_budget": "Project budget, ₸",
        "save_project": "Save project",
        "delete": "Delete",
        "upload": "Upload a drawing",
        "building_type": "Building type",
        "city": "City",
        "notes": "Additional information",
        "start_analysis": "Start analysis",
        "analysis_result": "Analysis result",
        "assistant_intro": "Hello! I'm AI Architect. I can help with layouts, functional zoning and architectural design.",
        "clear_chat": "Clear chat",
        "ask": "Type your question...",
        "budget_title": "Construction budget calculator",
        "length": "Room length, m",
        "width": "Room width, m",
        "height": "Wall height, m",
        "openings": "Window and door area, m²",
        "waste": "Material allowance, %",
        "budget_limit": "Your budget, ₸",
        "calculate": "Calculate",
        "scale_title": "Scale dimension converter",
        "real_scale": "Original scale",
        "target_scale": "Target scale",
        "dimension": "Drawing dimension",
        "unit": "Measurement unit",
        "convert": "Convert",
        "result": "Result",
        "analytics_title": "Workspace statistics",
        "settings_title": "Application settings",
        "language": "Interface language",
        "about": "About",
        "version": "Version",
        "disclaimer": "AI results are for informational purposes. Verify design decisions before using them in construction documentation.",
    },
}


# =========================================================
# SESSION STATE
# =========================================================

DEFAULTS = {
    "language": "ru",
    "page": "dashboard",
    "projects": [],
    "reports": [],
    "chat": [],
    "total_budget": 0,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


LANG = st.session_state.language
T = TRANSLATIONS.get(LANG, TRANSLATIONS["ru"])


# =========================================================
# THEME: OMNIBUILD OS
# =========================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

    :root {
        --bg: #080D1A;
        --bg-secondary: #0D1425;
        --sidebar: #0B1222;
        --card: #121D31;
        --card-hover: #182640;
        --border: #25334D;
        --text: #F1F5FF;
        --muted: #91A0BA;
        --purple: #9275FF;
        --purple-dark: #7053E8;
        --cyan: #43D9E8;
        --success: #36CFA0;
        --danger: #FF7185;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 80% 0%, rgba(91, 78, 190, 0.15), transparent 35%),
            radial-gradient(ellipse at 0% 40%, rgba(44, 145, 183, 0.08), transparent 30%),
            var(--bg);
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: rgba(8, 13, 26, 0.8);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0B1427 0%, #080E1B 100%);
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.4rem;
    }

    [data-testid="stSidebar"] * {
        color: var(--text);
    }

    .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3, h4 {
        font-family: 'Space Grotesk', sans-serif !important;
        color: var(--text) !important;
        letter-spacing: -0.5px;
    }

    p, label, span {
        color: inherit;
    }

    .brand {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.45rem;
        font-weight: 800;
        letter-spacing: -1px;
        padding: 0.3rem 0 0.2rem 0;
    }

    .brand span {
        color: var(--purple);
    }

    .brand-caption {
        color: var(--muted);
        font-size: 0.7rem;
        letter-spacing: 2px;
        margin-bottom: 1.8rem;
    }

    .sidebar-label {
        color: #71819D;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 1.6px;
        margin: 1.3rem 0 0.5rem 0;
    }

    .hero {
        position: relative;
        overflow: hidden;
        padding: 2.4rem;
        border-radius: 24px;
        border: 1px solid #38416B;
        background:
            radial-gradient(circle at 85% 20%, rgba(67, 217, 232, 0.22), transparent 28%),
            linear-gradient(120deg, #25244B 0%, #182640 55%, #102B3B 100%);
        margin-bottom: 1.5rem;
    }

    .hero-tag {
        display: inline-block;
        color: #C7C1FF;
        background: rgba(146, 117, 255, 0.16);
        border: 1px solid rgba(146, 117, 255, 0.35);
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 1px;
        margin-bottom: 1rem;
    }

    .hero h1 {
        font-size: clamp(2rem, 4vw, 3.2rem);
        line-height: 1.1;
        margin: 0 0 0.8rem 0;
        color: white !important;
    }

    .hero p {
        color: #C3CDE0;
        max-width: 650px;
        font-size: 1rem;
        line-height: 1.7;
        margin-bottom: 0;
    }

    .section-heading {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.35rem;
        font-weight: 700;
        margin: 1.8rem 0 0.25rem 0;
        color: var(--text);
    }

    .section-description {
        color: var(--muted);
        font-size: 0.85rem;
        margin-bottom: 1rem;
    }

    .metric-card {
        background: linear-gradient(145deg, #17243B, #101A2D);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 1.2rem 1.3rem;
        min-height: 125px;
        transition: 0.2s ease;
    }

    .metric-card:hover {
        border-color: var(--purple);
        transform: translateY(-3px);
    }

    .metric-label {
        color: var(--muted);
        font-size: 0.78rem;
        margin-bottom: 0.7rem;
    }

    .metric-value {
        font-family: 'Space Grotesk', sans-serif;
        color: white;
        font-size: 1.8rem;
        font-weight: 700;
    }

    .metric-icon {
        font-size: 1.2rem;
        margin-bottom: 0.4rem;
    }

    .tool-card {
        background: linear-gradient(145deg, #17243B, #101A2D);
        border: 1px solid var(--border);
        border-radius: 17px;
        padding: 1.15rem;
        min-height: 135px;
        margin-bottom: 0.6rem;
        transition: 0.2s ease;
    }

    .tool-card:hover {
        background: var(--card-hover);
        border-color: var(--purple);
        transform: translateY(-2px);
    }

    .tool-icon {
        font-size: 1.5rem;
        margin-bottom: 0.6rem;
    }

    .tool-title {
        font-weight: 700;
        color: white;
        font-size: 0.95rem;
        margin-bottom: 0.3rem;
    }

    .tool-description {
        color: var(--muted);
        font-size: 0.78rem;
        line-height: 1.5;
    }

    .content-card {
        background: linear-gradient(145deg, #142139, #101A2D);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 1.3rem;
        margin-bottom: 1rem;
    }

    .project-card {
        background: #121D31;
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1.1rem;
        margin-bottom: 0.7rem;
    }

    .project-name {
        font-size: 1rem;
        font-weight: 700;
        color: white;
    }

    .project-meta {
        color: var(--muted);
        font-size: 0.8rem;
        margin-top: 0.4rem;
    }

    .status-pill {
        display: inline-block;
        background: rgba(54, 207, 160, 0.12);
        color: #55E0B2;
        border: 1px solid rgba(54, 207, 160, 0.25);
        border-radius: 20px;
        padding: 4px 9px;
        font-size: 0.7rem;
    }

    .info-box {
        background: rgba(67, 217, 232, 0.07);
        border: 1px solid rgba(67, 217, 232, 0.2);
        border-radius: 13px;
        padding: 0.9rem 1rem;
        color: #C5DCE5;
        font-size: 0.85rem;
        margin: 0.8rem 0;
    }

    .warning-box {
        background: rgba(255, 113, 133, 0.08);
        border: 1px solid rgba(255, 113, 133, 0.2);
        border-radius: 13px;
        padding: 0.9rem 1rem;
        color: #FFD0D7;
        font-size: 0.85rem;
        margin: 0.8rem 0;
    }

    .stButton > button {
        background: linear-gradient(110deg, #9275FF, #6B83F5);
        color: white !important;
        border: none;
        border-radius: 11px;
        padding: 0.55rem 1.1rem;
        font-weight: 700;
        transition: 0.2s ease;
    }

    .stButton > button:hover {
        background: linear-gradient(110deg, #A58DFF, #7B9BFF);
        border: none;
        box-shadow: 0 5px 20px rgba(123, 110, 255, 0.22);
        transform: translateY(-1px);
    }

    .stButton > button:focus {
        box-shadow: 0 0 0 2px rgba(146, 117, 255, 0.4);
    }

    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea,
    .stSelectbox div[data-baseweb="select"] > div {
        background: #0D1729 !important;
        color: white !important;
        border-color: #2A3A57 !important;
        border-radius: 10px !important;
    }

    .stFileUploader section {
        background: #101B2E;
        border: 1px dashed #53658A;
        border-radius: 15px;
    }

    .stFileUploader section:hover {
        border-color: var(--purple);
    }

    [data-testid="stMetric"] {
        background: #121D31;
        border: 1px solid var(--border);
        padding: 1rem;
        border-radius: 14px;
    }

    [data-testid="stMetricValue"] {
        color: white;
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted);
    }

    .stProgress > div > div {
        background: linear-gradient(90deg, var(--purple), var(--cyan));
    }

    hr {
        border-color: var(--border);
    }

    [data-testid="stExpander"] {
        background: #111D31;
        border: 1px solid var(--border);
        border-radius: 12px;
    }

    [data-testid="stChatMessage"] {
        background: #121D31;
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 0.8rem;
    }

    .footer {
        color: #64738F;
        text-align: center;
        font-size: 0.75rem;
        padding: 2rem 0 0.5rem 0;
    }

    @media (max-width: 768px) {
        .block-container {
            padding: 1rem 1rem 3rem 1rem;
        }

        .hero {
            padding: 1.5rem;
            border-radius: 18px;
        }

        .hero h1 {
            font-size: 2rem;
        }

        .metric-card {
            min-height: 110px;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            transition-duration: 0.01ms !important;
            animation-duration: 0.01ms !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# HELPERS
# =========================================================

def go_to(page):
    st.session_state.page = page
    st.rerun()


def money(value):
    try:
        return f"{float(value):,.0f} ₸".replace(",", " ")
    except (ValueError, TypeError):
        return "0 ₸"


def section_title(title, description=""):
    st.markdown(
        f"""
        <div class="section-heading">{html.escape(str(title))}</div>
        <div class="section-description">{html.escape(str(description))}</div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(icon, label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-icon">{icon}</div>
            <div class="metric-label">{html.escape(str(label))}</div>
            <div class="metric-value">{html.escape(str(value))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def tool_card(icon, title, description):
    st.markdown(
        f"""
        <div class="tool-card">
            <div class="tool-icon">{icon}</div>
            <div class="tool-title">{html.escape(str(title))}</div>
            <div class="tool-description">{html.escape(str(description))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_gemini_key():
    key = os.getenv("GEMINI_API_KEY")

    if not key:
        try:
            key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            key = None

    return key


def show_report(report):
    if not isinstance(report, dict):
        st.error("AI вернул данные в неожиданном формате.")
        st.write(report)
        return

    if report.get("error"):
        st.error(str(report.get("error")))
        return

    st.markdown(f"### {T['analysis_result']}")

    score = report.get("score")
    if score is None:
        score = report.get("overall_score")

    if score is not None:
        try:
            score = max(0, min(100, float(score)))
            col1, col2 = st.columns([1, 2])

            with col1:
                st.metric("Общая оценка", f"{score:.0f}/100")

            with col2:
                st.progress(score / 100)
                st.caption("Оценка AI по результатам анализа.")
        except (ValueError, TypeError):
            pass

    summary = (
        report.get("summary")
        or report.get("overall_summary")
        or report.get("conclusion")
    )

    if summary:
        st.markdown(
            f"""
            <div class="content-card">
                <b>Общее заключение</b><br><br>
                {html.escape(str(summary))}
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Rooms
    rooms = report.get("rooms", [])
    if rooms:
        st.markdown("#### Помещения")

        if isinstance(rooms, list):
            rows = []
            for room in rooms:
                if isinstance(room, dict):
                    rows.append({
                        "Помещение": room.get("name", "Не указано"),
                        "Площадь, м²": room.get("area_m2", room.get("area", "-")),
                        "Зона": room.get("zone", "-"),
                    })
                else:
                    rows.append({"Помещение": str(room), "Площадь, м²": "-", "Зона": "-"})

            st.dataframe(
                pd.DataFrame(rows),
                use_container_width=True,
                hide_index=True,
            )

    # Problems / checks
    checks = (
        report.get("checks")
        or report.get("problems")
        or report.get("issues")
        or []
    )

    if checks:
        st.markdown("#### Замечания и результаты проверки")

        for index, item in enumerate(checks, 1):
            if isinstance(item, dict):
                title = (
                    item.get("title")
                    or item.get("name")
                    or item.get("issue")
                    or f"Замечание {index}"
                )
                description = (
                    item.get("description")
                    or item.get("details")
                    or item.get("advice")
                    or item.get("recommendation")
                    or ""
                )
                severity = item.get("severity", item.get("status", ""))
                with st.expander(f"{index}. {title}"):
                    if severity:
                        st.caption(f"Статус: {severity}")
                    if description:
                        st.write(description)
                    for key, value in item.items():
                        if key not in {
                            "title", "name", "issue", "description",
                            "details", "advice", "recommendation",
                            "severity", "status"
                        }:
                            st.write(f"**{key}:** {value}")
            else:
                st.write(f"{index}. {item}")

    # Recommendations
    recommendations = report.get("recommendations", [])
    if recommendations:
        st.markdown("#### Рекомендации")

        for index, recommendation in enumerate(recommendations, 1):
            if isinstance(recommendation, dict):
                recommendation = (
                    recommendation.get("text")
                    or recommendation.get("description")
                    or str(recommendation)
                )

            st.markdown(
                f"""
                <div class="content-card">
                    <b>{index}.</b> {html.escape(str(recommendation))}
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Other report fields
    known_fields = {
        "score", "overall_score", "summary", "overall_summary",
        "conclusion", "rooms", "checks", "problems", "issues",
        "recommendations", "error"
    }

    other_fields = {
        key: value
        for key, value in report.items()
        if key not in known_fields
    }

    if other_fields:
        with st.expander("Дополнительная информация"):
            for key, value in other_fields.items():
                st.write(f"**{key}:**")
                st.write(value)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown(
        """
        <div class="brand">OMNI<span>BUILD</span></div>
        <div class="brand-caption">ARCHITECTURE WORKSPACE</div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="sidebar-label">{T["navigation"]}</div>',
        unsafe_allow_html=True,
    )

    pages = {
        "dashboard": ("⌂", T["dashboard"]),
        "projects": ("▦", T["projects"]),
        "analysis": ("⌕", T["analysis"]),
        "assistant": ("✳", T["assistant"]),
        "budget": ("◈", T["budget"]),
        "scale": ("↔", T["scale"]),
        "analytics": ("▥", T["analytics"]),
        "settings": ("⚙", T["settings"]),
    }

    for page_key, (icon, label) in pages.items():
        if st.button(
            f"{icon}   {label}",
            key=f"nav_{page_key}",
            use_container_width=True,
            type="primary" if st.session_state.page == page_key else "secondary",
        ):
            go_to(page_key)

    st.markdown("---")

    st.markdown(
        f'<div class="sidebar-label">{T["workspace"]}</div>',
        unsafe_allow_html=True,
    )

    st.caption(f"📁 {len(st.session_state.projects)} projects")
    st.caption(f"📐 {len(st.session_state.reports)} analyses")

    st.markdown("---")

    selected_language = st.selectbox(
        T["language"],
        list(LANGUAGES.keys()),
        index=list(LANGUAGES.values()).index(st.session_state.language),
        key="sidebar_language",
    )

    new_language = LANGUAGES[selected_language]

    if new_language != st.session_state.language:
        st.session_state.language = new_language
        st.rerun()

    st.markdown(
        """
        <div style="color:#71819D;font-size:0.7rem;margin-top:1rem;">
            OMNIBUILD OS · PLANWISE AI<br>
            Version 3.0
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# DASHBOARD
# =========================================================

if st.session_state.page == "dashboard":

    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-tag">OMNIBUILD OS · DIGITAL ARCHITECTURE</div>
            <h1>{T["welcome"]}</h1>
            <p>{T["subtitle"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    projects_count = len(st.session_state.projects)
    reports_count = len(st.session_state.reports)
    total_budget = sum(
        float(project.get("budget", 0) or 0)
        for project in st.session_state.projects
    )

    m1, m2, m3 = st.columns(3)

    with m1:
        metric_card("▦", T["projects_count"], projects_count)

    with m2:
        metric_card("⌕", T["reports_count"], reports_count)

    with m3:
        metric_card("◈", T["budget_total"], money(total_budget))

    section_title(
        T["tools"],
        "Основные инструменты для архитектурной работы."
    )

    tool_columns = st.columns(4)

    tools = [
        ("📁", T["projects"], "Создавай и храни свои проекты.", "projects"),
        ("📐", T["analysis"], "Анализируй архитектурные чертежи.", "analysis"),
        ("✳", T["assistant"], "Общайся с AI-архитектором.", "assistant"),
        ("◈", T["budget"], "Рассчитывай материалы и расходы.", "budget"),
        ("↔", T["scale"], "Переводи размеры между масштабами.", "scale"),
        ("▥", T["analytics"], "Следи за статистикой проектов.", "analytics"),
        ("⚙", T["settings"], "Управляй настройками приложения.", "settings"),
    ]

    for index, (icon, title, description, page) in enumerate(tools):
        with tool_columns[index % 4]:
            tool_card(icon, title, description)

            if st.button(
                "Открыть →",
                key=f"dashboard_tool_{page}",
                use_container_width=True,
            ):
                go_to(page)

    section_title(T["recent"], "Последняя активность в твоём пространстве.")

    if st.session_state.projects:
        for project in st.session_state.projects[-3:][::-1]:
            st.markdown(
                f"""
                <div class="project-card">
                    <div class="project-name">
                        {html.escape(str(project.get("name", "Без названия")))}
                    </div>
                    <div class="project-meta">
                        {html.escape(str(project.get("type", "Не указан тип")))}
                        · {money(project.get("budget", 0))}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info(T["no_projects"])

    st.markdown(
        f'<div class="footer">{T["disclaimer"]}</div>',
        unsafe_allow_html=True,
    )


# =========================================================
# PROJECTS
# =========================================================

elif st.session_state.page == "projects":

    section_title(
        T["projects"],
        "Создавай проекты и храни основные сведения о них."
    )

    left, right = st.columns([1, 1.4])

    with left:
        st.markdown('<div class="content-card">', unsafe_allow_html=True)
        st.markdown(f"### {T['create_project']}")

        with st.form("create_project_form", clear_on_submit=True):
            project_name = st.text_input(T["project_name"])

            project_type = st.selectbox(
                T["project_type"],
                [
                    "Жилое здание",
                    "Общественное здание",
                    "Выставочный павильон",
                    "Частный дом",
                    "Коммерческий объект",
                    "Другое",
                ],
            )

            project_budget = st.number_input(
                T["project_budget"],
                min_value=0,
                value=0,
                step=100000,
            )

            submitted = st.form_submit_button(
                T["save_project"],
                use_container_width=True,
            )

            if submitted:
                if not project_name.strip():
                    st.error("Введи название проекта.")
                else:
                    st.session_state.projects.append({
                        "name": project_name.strip(),
                        "type": project_type,
                        "budget": float(project_budget),
                    })

                    st.success("Проект добавлен.")
                    st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("### Список проектов")

        if not st.session_state.projects:
            st.info(T["no_projects"])
        else:
            for index, project in enumerate(st.session_state.projects):
                with st.container():
                    st.markdown(
                        f"""
                        <div class="project-card">
                            <div class="project-name">
                                {html.escape(str(project.get("name", "")))}
                            </div>
                            <div class="project-meta">
                                {html.escape(str(project.get("type", "")))}
                                · {money(project.get("budget", 0))}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    if st.button(
                        f"🗑 {T['delete']}",
                        key=f"delete_project_{index}",
                    ):
                        st.session_state.projects.pop(index)
                        st.rerun()


# =========================================================
# DRAWING ANALYSIS
# =========================================================

elif st.session_state.page == "analysis":

    section_title(
        T["analysis"],
        "Загрузи план здания и получи анализ от искусственного интеллекта."
    )

    st.markdown(
        """
        <div class="info-box">
            Поддерживаются изображения PNG, JPG, JPEG и WEBP.
            Загружай чертёж с читаемыми обозначениями и размерами.
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        T["upload"],
        type=["png", "jpg", "jpeg", "webp"],
    )

    if uploaded_file:
        st.image(
            uploaded_file,
            caption=uploaded_file.name,
            use_container_width=True,
        )

    col1, col2 = st.columns(2)

    with col1:
        building_type = st.selectbox(
            T["building_type"],
            [
                "Жилое здание",
                "Частный дом",
                "Общественное здание",
                "Офисное здание",
                "Выставочный павильон",
                "Другое",
            ],
        )

    with col2:
        city = st.text_input(T["city"], value="Алматы")

    notes = st.text_area(
        T["notes"],
        placeholder="Например: проверь планировку, функциональные зоны, проходы и расположение помещений.",
        height=110,
    )

    if st.button(
        T["start_analysis"],
        use_container_width=True,
        disabled=uploaded_file is None,
    ):
        api_key = get_gemini_key()

        if not api_key:
            st.error(
                "Не найден GEMINI_API_KEY. Добавь ключ в Secrets проекта Streamlit."
            )
        else:
            full_notes = (
                f"Тип здания: {building_type}. "
                f"Город: {city}. "
                f"Дополнительные пожелания: {notes}"
            )

            try:
                with st.spinner("AI анализирует чертёж..."):
                    result = analyze_drawing_bytes(
                        uploaded_file.getvalue(),
                        api_key=api_key,
                        notes=full_notes,
                    )

                if isinstance(result, dict) and not result.get("error"):
                    st.session_state.reports.append({
                        "filename": uploaded_file.name,
                        "building_type": building_type,
                        "city": city,
                        "result": result,
                    })

                    st.success("Анализ завершён.")
                    show_report(result)
                else:
                    show_report(result)

            except Exception as error:
                st.error(f"Ошибка анализа: {error}")

    if st.session_state.reports:
        section_title("История анализов", "Ранее загруженные чертежи.")

        for index, report in enumerate(
            st.session_state.reports[::-1]
        ):
            with st.expander(
                f"📄 {report.get('filename', 'Чертёж')} · {report.get('building_type', '')}"
            ):
                show_report(report.get("result", {}))


# =========================================================
# AI ARCHITECT
# =========================================================

elif st.session_state.page == "assistant":

    section_title(
        T["assistant"],
        "Твой AI-помощник по архитектуре и проектированию."
    )

    st.markdown(
        f"""
        <div class="content-card">
            <b>✳ AI Architect</b><br><br>
            {T["assistant_intro"]}
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([4, 1])

    with col2:
        if st.button(T["clear_chat"], use_container_width=True):
            st.session_state.chat = []
            st.rerun()

    for message in st.session_state.chat:
        role = message.get("role", "user")
        content = message.get("content", "")

        with st.chat_message(role):
            st.markdown(content)

    prompt = st.chat_input(T["ask"])

    if prompt:
        st.session_state.chat.append({
            "role": "user",
            "content": prompt,
        })

        try:
            api_key = get_groq_key()

            if not api_key:
                try:
                    api_key = st.secrets.get("GROQ_API_KEY")
                except Exception:
                    api_key = None

            if not api_key:
                st.error(
                    "Не найден GROQ_API_KEY. Добавь ключ в Secrets проекта Streamlit."
                )
            else:
                with st.spinner("AI Architect готовит ответ..."):
                    answer = ask_model(
                        st.session_state.chat[-20:],
                        api_key,
                    )

                if not answer:
                    answer = "Не удалось получить ответ. Попробуй ещё раз."

                st.session_state.chat.append({
                    "role": "assistant",
                    "content": str(answer),
                })

        except Exception as error:
            st.session_state.chat.append({
                "role": "assistant",
                "content": f"Произошла ошибка: {error}",
            })

        st.rerun()


# =========================================================
# BUDGET CALCULATOR
# =========================================================

elif st.session_state.page == "budget":

    section_title(
        T["budget"],
        "Рассчитай площадь помещения, количество материалов и ориентировочные расходы."
    )

    st.markdown(
        """
        <div class="info-box">
            Расчёт основан на введённых размерах и ценах.
            Укажи актуальную стоимость материалов в таблице.
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        length = st.number_input(
            T["length"],
            min_value=0.1,
            value=5.0,
            step=0.1,
        )

    with col2:
        width = st.number_input(
            T["width"],
            min_value=0.1,
            value=4.0,
            step=0.1,
        )

    with col3:
        height = st.number_input(
            T["height"],
            min_value=0.1,
            value=2.8,
            step=0.1,
        )

    col4, col5, col6 = st.columns(3)

    with col4:
        openings = st.number_input(
            T["openings"],
            min_value=0.0,
            value=2.5,
            step=0.1,
        )

    with col5:
        waste = st.number_input(
            T["waste"],
            min_value=0,
            max_value=100,
            value=10,
            step=1,
        )

    with col6:
        budget_limit = st.number_input(
            T["budget_limit"],
            min_value=0,
            value=1000000,
            step=50000,
        )

    floor_area = length * width
    perimeter = 2 * (length + width)
    wall_area = max(0, perimeter * height - openings)

    floor_with_waste = floor_area * (1 + waste / 100)
    wall_with_waste = wall_area * (1 + waste / 100)
    perimeter_with_waste = perimeter * (1 + waste / 100)

    st.markdown("### Геометрические расчёты")

    m1, m2, m3 = st.columns(3)

    with m1:
        st.metric("Площадь пола", f"{floor_area:.2f} м²")

    with m2:
        st.metric("Площадь стен", f"{wall_area:.2f} м²")

    with m3:
        st.metric("Периметр", f"{perimeter:.2f} м")

    materials = pd.DataFrame([
        {
            "Материал": "Ламинат",
            "Количество": round(floor_with_waste, 2),
            "Единица": "м²",
            "Цена за единицу": 6500,
        },
        {
            "Материал": "Подложка",
            "Количество": round(floor_with_waste, 2),
            "Единица": "м²",
            "Цена за единицу": 900,
        },
        {
            "Материал": "Плинтус",
            "Количество": round(perimeter_with_waste, 2),
            "Единица": "м",
            "Цена за единицу": 1200,
        },
        {
            "Материал": "Шпаклёвка",
            "Количество": round(wall_with_waste, 2),
            "Единица": "м²",
            "Цена за единицу": 1800,
        },
        {
            "Материал": "Краска для стен",
            "Количество": round(wall_with_waste, 2),
            "Единица": "м²",
            "Цена за единицу": 1200,
        },
        {
            "Материал": "Краска для потолка",
            "Количество": round(floor_with_waste, 2),
            "Единица": "м²",
            "Цена за единицу": 1100,
        },
    ])

    st.markdown("### Смета материалов")
    st.caption("Измени цены в таблице под свои условия.")

    edited_materials = st.data_editor(
        materials,
        use_container_width=True,
        hide_index=True,
        disabled=["Материал", "Количество", "Единица"],
        column_config={
            "Количество": st.column_config.NumberColumn(format="%.2f"),
            "Цена за единицу": st.column_config.NumberColumn(
                min_value=0,
                step=100,
                format="%d ₸",
            ),
        },
    )

    edited_materials["Итого"] = (
        edited_materials["Количество"]
        * edited_materials["Цена за единицу"]
    )

    total_cost = float(edited_materials["Итого"].sum())

    st.markdown("### Итоговая стоимость")

    a, b = st.columns(2)

    with a:
        st.metric("Общая стоимость", money(total_cost))

    with b:
        st.metric("Твой бюджет", money(budget_limit))

    if budget_limit > 0:
        difference = budget_limit - total_cost

        if difference >= 0:
            st.success(
                f"Бюджета хватит. Остаток: {money(difference)}"
            )
        else:
            st.error(
                f"Бюджета не хватает. Нужно дополнительно: {money(abs(difference))}"
            )

        st.progress(
            min(total_cost / budget_limit, 1.0)
        )

    st.dataframe(
        edited_materials,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Расчёт ориентировочный. Он не учитывает стоимость работ, доставку, "
        "подготовку основания и дополнительные строительные расходы."
    )


# =========================================================
# SCALE CONVERTER
# =========================================================

elif st.session_state.page == "scale":

    section_title(
        T["scale"],
        "Переводи размеры между архитектурными масштабами."
    )

    scales = [1, 10, 20, 25, 50, 75, 100, 125, 150, 200, 250, 500, 1000]

    col1, col2 = st.columns(2)

    with col1:
        source_scale = st.selectbox(
            T["real_scale"],
            scales,
            index=scales.index(100),
            format_func=lambda x: f"1:{x}",
        )

    with col2:
        target_scale = st.selectbox(
            T["target_scale"],
            scales,
            index=scales.index(50),
            format_func=lambda x: f"1:{x}",
        )

    dimension = st.number_input(
        T["dimension"],
        min_value=0.0,
        value=5.0,
        step=0.1,
    )

    unit = st.selectbox(
        T["unit"],
        ["мм", "см", "м"],
    )

    if st.button(T["convert"], use_container_width=True):
        unit_to_mm = {
            "мм": 1,
            "см": 10,
            "м": 1000,
        }

        original_mm = dimension * unit_to_mm[unit]

        real_dimension_mm = original_mm * source_scale
        converted_mm = real_dimension_mm / target_scale

        if unit == "мм":
            converted = converted_mm
            result_unit = "мм"
        elif unit == "см":
            converted = converted_mm / 10
            result_unit = "см"
        else:
            converted = converted_mm / 1000
            result_unit = "м"

        st.markdown(
            f"""
            <div class="hero">
                <div class="hero-tag">CONVERSION RESULT</div>
                <h1>{converted:.3f} {result_unit}</h1>
                <p>
                    Размер {dimension:g} {unit} в масштабе 1:{source_scale}
                    равен {converted:.3f} {result_unit}
                    в масштабе 1:{target_scale}.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with st.expander("Формула расчёта"):
        st.latex(
            r"L_2 = L_1 \\times \\frac{M_1}{M_2}"
        )
        st.write(
            "L1 — исходный размер на чертеже. "
            "M1 — исходный масштаб. "
            "M2 — новый масштаб. "
            "L2 — размер в новом масштабе."
        )


# =========================================================
# ANALYTICS
# =========================================================

elif st.session_state.page == "analytics":

    section_title(
        T["analytics_title"],
        "Обзор активности и результатов твоих проектов."
    )

    projects = st.session_state.projects
    reports = st.session_state.reports

    total_budget = sum(
        float(project.get("budget", 0) or 0)
        for project in projects
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(T["projects_count"], len(projects))

    with col2:
        st.metric(T["reports_count"], len(reports))

    with col3:
        st.metric(T["budget_total"], money(total_budget))

    st.markdown("### Бюджет проектов")

    if projects:
        budget_data = pd.DataFrame([
            {
                "Проект": project.get("name", "Без названия"),
                "Бюджет": float(project.get("budget", 0) or 0),
            }
            for project in projects
        ])

        st.bar_chart(
            budget_data.set_index("Проект"),
            use_container_width=True,
        )
    else:
        st.info("Добавь проекты, чтобы увидеть статистику бюджета.")

    st.markdown("### История анализов")

    if reports:
        report_data = pd.DataFrame([
            {
                "Чертёж": report.get("filename", "Чертёж"),
                "Тип здания": report.get("building_type", "-"),
                "Город": report.get("city", "-"),
            }
            for report in reports
        ])

        st.dataframe(
            report_data,
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("Пока нет результатов анализа.")


# =========================================================
# SETTINGS
# =========================================================

elif st.session_state.page == "settings":

    section_title(
        T["settings_title"],
        "Информация о приложении и его подключениях."
    )

    st.markdown(
        """
        <div class="hero">
            <div class="hero-tag">ARCHITECTURE SOFTWARE</div>
            <h1>OMNIBUILD OS</h1>
            <p>
                PLANWISE AI — цифровой помощник для архитекторов,
                студентов архитектурных специальностей и проектировщиков.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            <div class="content-card">
                <h3>Основные функции</h3>
                <p>📐 Анализ архитектурных чертежей</p>
                <p>✳ AI Architect</p>
                <p>◈ Расчёт строительного бюджета</p>
                <p>↔ Конвертер архитектурных масштабов</p>
                <p>▥ Аналитика проектов</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="content-card">
                <h3>Технологии</h3>
                <p>Python</p>
                <p>Streamlit</p>
                <p>Google Gemini API</p>
                <p>Groq API</p>
                <p>Pandas</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Статус подключений")

    gemini_key = get_gemini_key()

    try:
        groq_key = get_groq_key()
    except Exception:
        groq_key = None

    if not groq_key:
        try:
            groq_key = st.secrets.get("GROQ_API_KEY")
        except Exception:
            groq_key = None

    c1, c2 = st.columns(2)

    with c1:
        if gemini_key:
            st.success("Gemini API: подключён")
        else:
            st.error("Gemini API: ключ не найден")

    with c2:
        if groq_key:
            st.success("Groq API: подключён")
        else:
            st.error("Groq API: ключ не найден")

    st.markdown("### Информация")

    st.write(f"**{T['version']}:** 3.0")
    st.write("**Интерфейс:** Streamlit")
    st.write("**Проект:** PLANWISE AI")
    st.write("**Тема:** OMNIBUILD OS")

    st.markdown(
        f"""
        <div class="warning-box">
            {T["disclaimer"]}
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <div class="footer">
        OMNIBUILD OS · PLANWISE AI<br>
        Designed for architectural thinking.
    </div>
    """,
    unsafe_allow_html=True,
)
