import os
import streamlit as st
from analyzer import analyze_drawing_bytes

st.set_page_config(
    page_title="Planwise.ai",
    page_icon="📐",
    layout="wide",
)

TEXTS = {
    "ru": {
        "brand_sub": "Архитектурный интеллект • Нормы РК • Масштабы • Расчёт материалов",
        "lang_label": "Язык / Тіл / Language",
        "tabs": [
            "Главная и новости",
            "Проверка норм РК",
            "Масштабы",
            "Материалы и смета",
        ],
        "hero_desc": (
            "Рабочее пространство Planwise.ai для студентов-архитекторов и проектировщиков: "
            "экспресс-проверка планов по нормам РК, перевод масштабов и расчёт материалов "
            "по размерам комнаты с редактируемой таблицей цен."
        ),
        "news_title": "Новости и тренды архитектуры",
        "news": [
            (
                "Урбанистика • РК",
                "Декабрь 2026",
                "Адаптация общественных пространств к перепадам температур",
                "В проектах благоустройства в Казахстане всё чаще сочетают теневые перголы, ветрозащитные экраны и проницаемые покрытия для отвода талых и дождевых вод.",
            ),
            (
                "BIM и ИИ",
                "Декабрь 2026",
                "Автоматическая сверка планов с нормами на ранней стадии",
                "Использование ИИ-ассистентов на этапе эскиза помогает быстрее замечать ошибки эвакуации, инсоляции и сейсмической компоновки до передачи в BIM.",
            ),
            (
                "Материалы",
                "Декабрь 2026",
                "Модульные и сборные решения в малых архитектурных формах",
                "Сборные элементы и заводская точность сокращают отходы на площадке и ускоряют монтаж павильонов, навесов и городской мебели.",
            ),
        ],
        "checker_title": "Проверка чертежа по нормам РК",
        "checker_desc": "Загрузи картинку плана или чертежа, выбери город РК и опиши объект.",
        "lbl_file": "1. Картинка чертежа",
        "lbl_city": "2. Город / регион РК",
        "lbl_notes": "3. Описание объекта",
        "ph_notes": "Например: 3 этажа, жилой дом, эскиз",
        "btn_check": "Проверить",
        "no_file": "Сначала загрузи картинку чертежа.",
        "no_key": "Не найден GEMINI_API_KEY. Добавь его в Secrets / Environment Variables.",
        "spinner": "ИИ анализирует чертёж по нормам РК...",
        "score_label": "Итоговая оценка по нормам РК",
        "status_map": {
            "error": ("Нарушение", "🔴"),
            "fail": ("Нарушение", "🔴"),
            "ok": ("Соответствует", "🟢"),
            "pass": ("Соответствует", "🟢"),
            "warning": ("Внимание", "🟡"),
        },
        "lbl_comment": "Замечание",
        "lbl_fix": "Рекомендация",
        "scale_title": "Перевод между масштабами",
        "scale_desc": "Укажи исходный масштаб, размер на чертеже и целевой масштаб.",
        "lbl_scale_from": "Исходный масштаб (1 : N)",
        "lbl_scale_to": "Целевой масштаб (1 : M)",
        "lbl_size": "Размер на исходном чертеже",
        "lbl_unit": "Единица измерения",
        "units": {"mm": "миллиметры (мм)", "cm": "сантиметры (см)"},
        "scales": {
            1: "1:1 (натуральная величина)",
            10: "1:10 (узел / деталь)",
            20: "1:20 (фрагмент / узел)",
            50: "1:50 (план / разрез)",
            100: "1:100 (поэтажный план)",
            200: "1:200 (генплан / квартал)",
            500: "1:500 (топосъёмка / генплан)",
            1000: "1:1000 (планировка)",
        },
        "m_real_m": "Реальный размер (м)",
        "m_real_mm": "Реальный размер (мм)",
        "m_target_mm": "В масштабе 1:{n} (мм)",
        "m_target_cm": "В масштабе 1:{n} (см)",
        "mat_title": "Расчёт материалов по размерам комнаты",
        "mat_desc": "Введи габариты комнаты и запас. Цены можно менять прямо в таблице.",
        "lbl_len": "Длина комнаты (м)",
        "lbl_wid": "Ширина комнаты (м)",
        "lbl_hei": "Высота потолка (м)",
        "lbl_open": "Проёмы: окна и двери (м²)",
        "lbl_waste": "Запас на подрезку (%)",
        "lbl_curr": "Валюта",
        "m_floor": "Площадь пола",
        "m_perim": "Периметр",
        "m_walls": "Стены (минус проёмы)",
        "m_factor": "Запас",
        "col_take": "Брать",
        "col_name": "Материал",
        "col_basis": "База",
        "col_qty": "С запасом",
        "col_price": "Цена за ед.",
        "col_sum": "Сумма",
        "basis_labels": {
            "floor": "Пол",
            "perimeter": "Периметр",
            "wall_net": "Стены (нетто)",
        },
        "mat_names": {
            "floor_finish": "Ламинат / паркетная доска",
            "underlay": "Подложка под напольное покрытие",
            "plinth": "Плинтус напольный",
            "wall_putty": "Шпаклёвка стен (финишная)",
            "wall_paint": "Краска интерьерная для стен",
            "ceiling_paint": "Краска для потолка",
        },
        "total_label": "Итого по выбранным материалам (с запасом)",
        "btn_reset": "Сбросить цены по умолчанию",
        "cities": [
            ("Алматы", "Алматы (сейсмичность 9-10 баллов)"),
            ("Астана", "Астана (холодный климат, ветровой район)"),
            ("Шымкент", "Шымкент (южная зона инсоляции, сейсмичность 7-8 баллов)"),
            ("Караганда", "Караганда (центральный регион, холодный климат)"),
            ("Актобе", "Актобе (западный/северо-западный климат)"),
            ("Өскемен (Усть-Каменогорск)", "Өскемен / Усть-Каменогорск (восточный регион, сейсмичность)"),
            ("Атырау", "Атырау (прикаспийский климат, особые грунты)"),
            ("Тараз", "Тараз (сейсмический район, юг РК)"),
        ],
    },
    "kk": {
        "brand_sub": "Сәулет интеллекті • ҚР нормалары • Масштабтар • Материалдар есебі",
        "lang_label": "Тіл / Язык / Language",
        "tabs": [
            "Басты бет және жаңалықтар",
            "ҚР нормаларын тексеру",
            "Масштабтар",
            "Материалдар және смета",
        ],
        "hero_desc": (
            "Planwise.ai сәулет студенттері мен жобалаушыларға арналған жұмыс кеңістігі: "
            "сызбаларды ҚР нормалары бойынша тексеру, масштабтарды аудару және "
            "бөлме өлшемдері бойынша материалдарды баға кестесімен есептеу."
        ),
        "news_title": "Сәулет саласындағы жаңалықтар мен трендтер",
        "news": [
            (
                "Урбанистика • ҚР",
                "Желтоқсан 2026",
                "Қоғамдық кеңістіктерді температура ауытқуына бейімдеу",
                "Қазақстандағы абаттандыру жобаларында көлеңкелі перголалар, желден қорғайтын экрандар және еріген суды бұратын жабындар жиі қолданылады.",
            ),
            (
                "BIM және ЖИ",
                "Желтоқсан 2026",
                "Эскиз кезеңінде жоспарларды нормалармен жедел салыстыру",
                "ЖИ-көмекшілер эвакуация, инсоляция және сейсмикалық үйлесім қателерін BIM-ге бергенге дейін ертерек байқауға көмектеседі.",
            ),
            (
                "Материалдар",
                "Желтоқсан 2026",
                "Шағын сәулет нысандарындағы модульдік шешімдер",
                "Құрастырмалы элементтер мен зауыттық дәлдік алаңдағы қалдықты азайтып, павильондар мен шатырларды монтаждауды жеделдетеді.",
            ),
        ],
        "checker_title": "Сызбаны ҚР нормалары бойынша тексеру",
        "checker_desc": "Жоспар немесе сызба суретін жүктеңіз, ҚР қаласын таңдаңыз және нысанды сипаттаңыз.",
        "lbl_file": "1. Сызба суреті",
        "lbl_city": "2. Қала / ҚР өңірі",
        "lbl_notes": "3. Нысан сипаттамасы",
        "ph_notes": "Мысалы: 3 қабат, тұрғын үй, эскиз",
        "btn_check": "Тексеру",
        "no_file": "Алдымен сызба суретін жүктеңіз.",
        "no_key": "GEMINI_API_KEY табылмады. Баптауларға енгізіңіз.",
        "spinner": "ЖИ сызбаны ҚР нормалары бойынша талдап жатыр...",
        "score_label": "ҚР нормалары бойынша қорытынды баға",
        "status_map": {
            "error": ("Бұзушылық", "🔴"),
            "fail": ("Бұзушылық", "🔴"),
            "ok": ("Сәйкес келеді", "🟢"),
            "pass": ("Сәйкес келеді", "🟢"),
            "warning": ("Назар аударыңыз", "🟡"),
        },
        "lbl_comment": "Ескерту",
        "lbl_fix": "Ұсыныс",
        "scale_title": "Масштабтар арасында аудару",
        "scale_desc": "Бастапқы масштабты, сызбадағы өлшемді және жаңа масштабты көрсетіңіз.",
        "lbl_scale_from": "Бастапқы масштаб (1 : N)",
        "lbl_scale_to": "Мақсатты масштаб (1 : M)",
        "lbl_size": "Бастапқы сызбадағы өлшем",
        "lbl_unit": "Өлшем бірлігі",
        "units": {"mm": "миллиметр (мм)", "cm": "сантиметр (см)"},
        "scales": {
            1: "1:1 (нақты өлшем)",
            10: "1:10 (торап / бөлшек)",
            20: "1:20 (фрагмент)",
            50: "1:50 (жоспар / қима)",
            100: "1:100 (қабат жоспары)",
            200: "1:200 (бас жоспар)",
            500: "1:500 (топотүсірілім)",
            1000: "1:1000 (жоспарлау)",
        },
        "m_real_m": "Нақты өлшем (м)",
        "m_real_mm": "Нақты өлшем (мм)",
        "m_target_mm": "1:{n} масштабында (мм)",
        "m_target_cm": "1:{n} масштабында (см)",
        "mat_title": "Бөлме өлшемдері бойынша материалдар есебі",
        "mat_desc": "Бөлме өлшемдерін және қорын енгізіңіз. Бағаны кестеде тікелей өзгертуге болады.",
        "lbl_len": "Бөлме ұзындығы (м)",
        "lbl_wid": "Бөлме ені (м)",
        "lbl_hei": "Төбе биіктігі (м)",
        "lbl_open": "Ойықтар: терезе мен есік (м²)",
        "lbl_waste": "Қиюға арналған қор (%)",
        "lbl_curr": "Валюта",
        "m_floor": "Еден ауданы",
        "m_perim": "Периметр",
        "m_walls": "Қабырға (ойықсыз)",
        "m_factor": "Қор",
        "col_take": "Алу",
        "col_name": "Материал",
        "col_basis": "База",
        "col_qty": "Қорымен",
        "col_price": "Бағасы",
        "col_sum": "Сомасы",
        "basis_labels": {
            "floor": "Еден",
            "perimeter": "Периметр",
            "wall_net": "Қабырға (нетто)",
        },
        "mat_names": {
            "floor_finish": "Ламинат / паркет тақтасы",
            "underlay": "Еден жабыны астындағы төсем",
            "plinth": "Еден ернеулігі (плинтус)",
            "wall_putty": "Қабырға сылағы (фиништік)",
            "wall_paint": "Қабырғаға арналған бояу",
            "ceiling_paint": "Төбеге арналған бояу",
        },
        "total_label": "Таңдалған материалдар бойынша жиыны (қорымен)",
        "btn_reset": "Бастапқы бағаларды қайтару",
        "cities": [
            ("Алматы", "Алматы (сейсмичность 9-10 баллов)"),
            ("Астана", "Астана (холодный климат, ветровой район)"),
            ("Шымкент", "Шымкент (южная зона инсоляции, сейсмичность 7-8 баллов)"),
            ("Қарағанды", "Караганда (центральный регион, холодный климат)"),
            ("Ақтөбе", "Актобе (западный/северо-западный климат)"),
            ("Өскемен", "Өскемен / Усть-Каменогорск (восточный регион, сейсмичность)"),
            ("Атырау", "Атырау (прикаспийский климат, особые грунты)"),
            ("Тараз", "Тараз (сейсмический район, юг РК)"),
        ],
    },
    "en": {
        "brand_sub": "Architectural AI • KZ Building Codes • Scales • Material Estimator",
        "lang_label": "Language / Язык / Тіл",
        "tabs": [
            "Home & News",
            "KZ Code Check",
            "Scale Converter",
            "Materials & Cost",
        ],
        "hero_desc": (
            "Planwise.ai workspace for architecture students and designers: "
            "quick drawing review against Kazakhstan building codes, scale conversion, "
            "and room material calculation with an editable price table."
        ),
        "news_title": "Architecture News & Trends",
        "news": [
            (
                "Urbanism • KZ",
                "December 2026",
                "Adapting Public Spaces to Temperature Swings",
                "Public realm projects in Kazakhstan increasingly pair shaded pergolas and wind screens with permeable surfaces for meltwater and rain runoff.",
            ),
            (
                "BIM & AI",
                "December 2026",
                "Early Code Checks Before Full BIM Modeling",
                "AI assistants during concept design help spot egress, daylighting, and seismic layout issues earlier before moving into detailed BIM.",
            ),
            (
                "Materials",
                "December 2026",
                "Modular & Prefab Solutions in Small Architecture",
                "Prefabricated components and factory accuracy reduce site waste and speed up assembly for pavilions, canopies, and street furniture.",
            ),
        ],
        "checker_title": "Drawing Check by Kazakhstan Codes",
        "checker_desc": "Upload a plan or drawing image, pick a city in Kazakhstan, and describe the project.",
        "lbl_file": "1. Drawing Image",
        "lbl_city": "2. City / Region in KZ",
        "lbl_notes": "3. Project Notes",
        "ph_notes": "Example: 3 floors, residential house, concept sketch",
        "btn_check": "Check",
        "no_file": "Please upload a drawing image first.",
        "no_key": "GEMINI_API_KEY is missing. Add it to Secrets / Environment Variables.",
        "spinner": "AI is analyzing the drawing against KZ codes...",
        "score_label": "Overall KZ Code Score",
        "status_map": {
            "error": ("Violation", "🔴"),
            "fail": ("Violation", "🔴"),
            "ok": ("Compliant", "🟢"),
            "pass": ("Compliant", "🟢"),
            "warning": ("Warning", "🟡"),
        },
        "lbl_comment": "Finding",
        "lbl_fix": "Recommendation",
        "scale_title": "Drawing Scale Converter",
        "scale_desc": "Choose the source scale, drawing size, and target scale.",
        "lbl_scale_from": "Source Scale (1 : N)",
        "lbl_scale_to": "Target Scale (1 : M)",
        "lbl_size": "Size on Source Drawing",
        "lbl_unit": "Measurement Unit",
        "units": {"mm": "millimeters (mm)", "cm": "centimeters (cm)"},
        "scales": {
            1: "1:1 (full size)",
            10: "1:10 (detail)",
            20: "1:20 (fragment)",
            50: "1:50 (plan / section)",
            100: "1:100 (floor plan)",
            200: "1:200 (site plan)",
            500: "1:500 (topography / site)",
            1000: "1:1000 (master plan)",
        },
        "m_real_m": "Real Size (m)",
        "m_real_mm": "Real Size (mm)",
        "m_target_mm": "At 1:{n} (mm)",
        "m_target_cm": "At 1:{n} (cm)",
        "mat_title": "Room Material & Budget Calculator",
        "mat_desc": "Enter room dimensions and waste allowance. Edit prices directly in the table.",
        "lbl_len": "Room Length (m)",
        "lbl_wid": "Room Width (m)",
        "lbl_hei": "Ceiling Height (m)",
        "lbl_open": "Openings: Windows & Doors (m²)",
        "lbl_waste": "Waste Allowance (%)",
        "lbl_curr": "Currency",
        "m_floor": "Floor Area",
        "m_perim": "Perimeter",
        "m_walls": "Walls (net)",
        "m_factor": "Waste",
        "col_take": "Include",
        "col_name": "Material",
        "col_basis": "Basis",
        "col_qty": "With Waste",
        "col_price": "Unit Price",
        "col_sum": "Total",
        "basis_labels": {
            "floor": "Floor",
            "perimeter": "Perimeter",
            "wall_net": "Walls (net)",
        },
        "mat_names": {
            "floor_finish": "Laminate / Hardwood Flooring",
            "underlay": "Floor Underlayment",
            "plinth": "Baseboard / Skirting",
            "wall_putty": "Wall Skim Coat / Putty",
            "wall_paint": "Interior Wall Paint",
            "ceiling_paint": "Ceiling Paint",
        },
        "total_label": "Total for Selected Materials (with waste)",
        "btn_reset": "Reset Default Prices",
        "cities": [
            ("Almaty", "Алматы (сейсмичность 9-10 баллов)"),
            ("Astana", "Астана (холодный климат, ветровой район)"),
            ("Shymkent", "Шымкент (южная зона инсоляции, сейсмичность 7-8 баллов)"),
            ("Karaganda", "Караганда (центральный регион, холодный климат)"),
            ("Aktobe", "Актобе (западный/северо-западный климат)"),
            ("Oskemen", "Өскемен / Усть-Каменогорск (восточный регион, сейсмичность)"),
            ("Atyrau", "Атырау (прикаспийский климат, особые грунты)"),
            ("Taraz", "Тараз (сейсмический район, юг РК)"),
        ],
    },
}

DEFAULT_PRICES = {
    "floor_finish": 6500.0,
    "underlay": 650.0,
    "plinth": 1400.0,
    "wall_putty": 1200.0,
    "wall_paint": 1800.0,
    "ceiling_paint": 1600.0,
}

MATERIAL_BASIS = {
    "floor_finish": ("floor", "м²"),
    "underlay": ("floor", "м²"),
    "plinth": ("perimeter", "м.п."),
    "wall_putty": ("wall_net", "м²"),
    "wall_paint": ("wall_net", "м²"),
    "ceiling_paint": ("floor", "м²"),
}


def get_api_key() -> str | None:
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key
    try:
        return st.secrets.get("GEMINI_API_KEY")
    except Exception:
        return None


if "lang" not in st.session_state:
    st.session_state.lang = "ru"

if "prices" not in st.session_state:
    st.session_state.prices = dict(DEFAULT_PRICES)

if "included" not in st.session_state:
    st.session_state.included = {k: True for k in DEFAULT_PRICES}
    st.session_state.included["ceiling_paint"] = False

# Верхняя панель с названием и языком
col_brand, col_lang = st.columns([3, 1])
with col_brand:
    st.title("Planwise.ai")
    st.caption(TEXTS[st.session_state.lang]["brand_sub"])

with col_lang:
    lang_choice = st.selectbox(
        TEXTS[st.session_state.lang]["lang_label"],
        options=["ru", "kk", "en"],
        index=["ru", "kk", "en"].index(st.session_state.lang),
        format_func=lambda x: {"ru": "РУС", "kk": "ҚАЗ", "en": "ENG"}[x],
    )
    if lang_choice != st.session_state.lang:
        st.session_state.lang = lang_choice
        st.rerun()

tr = TEXTS[st.session_state.lang]

tab_home, tab_checker, tab_scale, tab_materials = st.tabs(tr["tabs"])

# 1. ГЛАВНАЯ И НОВОСТИ
with tab_home:
    st.markdown(f"### Planwise.ai")
    st.write(tr["hero_desc"])
    st.divider()
    st.subheader(tr["news_title"])

    cols = st.columns(3)
    for idx, (tag, date_str, title, body) in enumerate(tr["news"]):
        with cols[idx % 3]:
            with st.container(border=True):
                st.caption(f"{tag} • {date_str}")
                st.markdown(f"**{title}**")
                st.write(body)

# 2. ПРОВЕРКА ЧЕРТЕЖА ПО НОРМАМ РК
with tab_checker:
    st.subheader(tr["checker_title"])
    st.caption(tr["checker_desc"])

    c1, c2 = st.columns(2)
    with c1:
        uploaded_file = st.file_uploader(
            tr["lbl_file"],
            type=["png", "jpg", "jpeg", "webp"],
        )
    with c2:
        city_labels = [c[0] for c in tr["cities"]]
        city_values = {c[0]: c[1] for c in tr["cities"]}
        selected_city_label = st.selectbox(tr["lbl_city"], city_labels)

    notes = st.text_input(tr["lbl_notes"], placeholder=tr["ph_notes"])

    if st.button(tr["btn_check"], type="primary"):
        if uploaded_file is None:
            st.warning(tr["no_file"])
        else:
            api_key = get_api_key()
            if not api_key:
                st.error(tr["no_key"])
            else:
                full_notes = (
                    f"Город / City: {city_values[selected_city_label]}. "
                    f"Язык ответа / Response language: {st.session_state.lang}. "
                    f"{notes}"
                )
                with st.spinner(tr["spinner"]):
                    data = analyze_drawing_bytes(
                        uploaded_file.getvalue(),
                        api_key=api_key,
                        notes=full_notes,
                    )

                if isinstance(data, dict) and "error" in data:
                    st.error(data["error"])
                elif isinstance(data, dict):
                    score = data.get("score", 0)
                    summary = data.get("summary", "")
                    st.metric(tr["score_label"], f"{score} / 100")
                    if summary:
                        st.info(summary)

                    for item in data.get("checks", []):
                        st_code = str(item.get("status", "warning")).lower()
                        st_text, st_icon = tr["status_map"].get(
                            st_code, tr["status_map"]["warning"]
                        )
                        norm_title = item.get("norm") or "Норма РК"
                        zone_text = f" • {item['zone']}" if item.get("zone") else ""
                        with st.container(border=True):
                            st.markdown(f"{st_icon} **{norm_title}**{zone_text} — *{st_text}*")
                            if item.get("comment"):
                                st.write(f"**{tr['lbl_comment']}:** {item['comment']}")
                            if item.get("fix"):
                                st.caption(f"**{tr['lbl_fix']}:** {item['fix']}")
                else:
                    st.code(str(data))

# 3. МАСШТАБЫ
with tab_scale:
    st.subheader(tr["scale_title"])
    st.caption(tr["scale_desc"])

    scale_keys = list(tr["scales"].keys())
    sc1, sc2 = st.columns(2)
    with sc1:
        n_from = st.selectbox(
            tr["lbl_scale_from"],
            options=scale_keys,
            index=scale_keys.index(50),
            format_func=lambda k: tr["scales"][k],
        )
    with sc2:
        n_to = st.selectbox(
            tr["lbl_scale_to"],
            options=scale_keys,
            index=scale_keys.index(100),
            format_func=lambda k: tr["scales"][k],
        )

    sz1, sz2 = st.columns(2)
    with sz1:
        raw_val = st.number_input(tr["lbl_size"], min_value=0.0, value=120.0, step=1.0)
    with sz2:
        unit = st.selectbox(
            tr["lbl_unit"],
            options=["mm", "cm"],
            format_func=lambda u: tr["units"][u],
        )

    input_mm = raw_val * 10.0 if unit == "cm" else raw_val
    real_mm = input_mm * n_from
    target_mm = real_mm / n_to

    k1, k2, k3, k4 = st.columns(4)
    k1.metric(tr["m_real_m"], f"{real_mm / 1000:.3f} м")
    k2.metric(tr["m_real_mm"], f"{real_mm:.0f} мм")
    k3.metric(tr["m_target_mm"].format(n=n_to), f"{target_mm:.1f} мм")
    k4.metric(tr["m_target_cm"].format(n=n_to), f"{target_mm / 10:.2f} см")

# 4. МАТЕРИАЛЫ И СМЕТА
with tab_materials:
    st.subheader(tr["mat_title"])
    st.caption(tr["mat_desc"])

    r1, r2, r3 = st.columns(3)
    with r1:
        length = st.number_input(tr["lbl_len"], min_value=0.1, value=5.0, step=0.1)
    with r2:
        width = st.number_input(tr["lbl_wid"], min_value=0.1, value=4.0, step=0.1)
    with r3:
        height = st.number_input(tr["lbl_hei"], min_value=0.5, value=2.8, step=0.1)

    o1, o2, o3 = st.columns(3)
    with o1:
        openings = st.number_input(tr["lbl_open"], min_value=0.0, value=3.5, step=0.1)
    with o2:
        waste = st.number_input(tr["lbl_waste"], min_value=0.0, max_value=50.0, value=10.0, step=1.0)
    with o3:
        currency = st.text_input(tr["lbl_curr"], value="₸")

    floor_area = length * width
    perimeter = 2.0 * (length + width)
    wall_net = max(0.0, perimeter * height - openings)
    factor = 1.0 + waste / 100.0

    rm1, rm2, rm3, rm4 = st.columns(4)
    rm1.metric(tr["m_floor"], f"{floor_area:.2f} м²")
    rm2.metric(tr["m_perim"], f"{perimeter:.2f} м")
    rm3.metric(tr["m_walls"], f"{wall_net:.2f} м²")
    rm4.metric(tr["m_factor"], f"+{waste:.0f}% (×{factor:.2f})")

    rows = []
    for mat_id, (basis, unit_str) in MATERIAL_BASIS.items():
        base_qty = {
            "floor": floor_area,
            "perimeter": perimeter,
            "wall_net": wall_net,
        }[basis]
        qty_with_waste = base_qty * factor
        rows.append({
            tr["col_take"]: st.session_state.included[mat_id],
            tr["col_name"]: tr["mat_names"][mat_id],
            "_id": mat_id,
            tr["col_basis"]: tr["basis_labels"][basis],
            tr["col_qty"]: round(qty_with_waste, 2),
            tr["col_price"]: float(st.session_state.prices[mat_id]),
            "_unit": unit_str,
        })

    # Собираем таблицу для редактирования в Streamlit
    import pandas as pd

    df = pd.DataFrame([
        {
            tr["col_take"]: r[tr["col_take"]],
            tr["col_name"]: r[tr["col_name"]],
            tr["col_basis"]: f"{r[tr['col_basis']]} ({r['_unit']})",
            tr["col_qty"]: r[tr["col_qty"]],
            tr["col_price"]: r[tr["col_price"]],
        }
        for r in rows
    ])

    edited_df = st.data_editor(
        df,
        hide_index=True,
        use_container_width=True,
        disabled=[tr["col_name"], tr["col_basis"], tr["col_qty"]],
    )

    total_sum = 0.0
    mat_ids = list(MATERIAL_BASIS.keys())
    for i, mat_id in enumerate(mat_ids):
        is_inc = bool(edited_df.loc[i, tr["col_take"]])
        new_price = max(0.0, float(edited_df.loc[i, tr["col_price"]] or 0.0))
        st.session_state.included[mat_id] = is_inc
        st.session_state.prices[mat_id] = new_price

        qty_val = float(edited_df.loc[i, tr["col_qty"]])
        if is_inc:
            total_sum += qty_val * new_price

    tot_col, reset_col = st.columns([3, 1])
    with tot_col:
        st.metric(tr["total_label"], f"{total_sum:,.0f} {currency}".replace(",", " "))
    with reset_col:
        if st.button(tr["btn_reset"]):
            st.session_state.prices = dict(DEFAULT_PRICES)
            st.rerun()
