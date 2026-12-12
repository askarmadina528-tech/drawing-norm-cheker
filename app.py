import io
import os
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw
from analyzer import analyze_drawing_bytes

st.set_page_config(
    page_title="Planwise.ai",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(circle at 50% 0%, rgba(56, 189, 248, 0.14), transparent 45%), #070d19;
            color: #f1f5f9;
        }
        .flaticon-hero {
            text-align: center;
            padding: 36px 20px 20px;
            max-width: 860px;
            margin: 0 auto;
        }
        .flaticon-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 999px;
            background: rgba(56, 189, 248, 0.14);
            border: 1px solid rgba(56, 189, 248, 0.35);
            color: #7dd3fc;
            font-size: 12px;
            font-weight: 700;
            margin-bottom: 12px;
        }
        .flaticon-title {
            font-size: 40px;
            font-weight: 800;
            color: #f8fafc;
            margin: 0 0 10px 0;
            letter-spacing: -0.5px;
        }
        .flaticon-title span {
            color: #38bdf8;
        }
        .flaticon-sub {
            color: #94a3b8;
            font-size: 16px;
            margin: 0 auto 22px;
            max-width: 680px;
        }
        .tag-row {
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 8px;
            margin-bottom: 12px;
        }
        .tag-pill {
            padding: 5px 12px;
            border-radius: 999px;
            background: #0f172a;
            border: 1px solid #24324a;
            color: #cbd5e1;
            font-size: 12px;
            font-weight: 600;
        }
        .triad-card {
            padding: 14px 16px;
            border-radius: 12px;
            border: 1px solid #24324a;
            background: #0f172a;
            height: 100%;
        }
        .triad-reason { border-left: 4px solid #f87171; }
        .triad-solution { border-left: 4px solid #4ade80; }
        .triad-limits { border-left: 4px solid #fbbf24; }
    </style>
    """,
    unsafe_allow_html=True,
)

LANG_ORDER = ["kk", "ru", "en"]
LANG_LABELS = {"kk": "ҚАЗ", "ru": "РУС", "en": "ENG"}

TEXTS = {
    "kk": {
        "brand_sub": "Сәулет интеллекті • ҚР нормалары • Масштабтар • Смета • AI Design Assistant",
        "menu_title": "Мәзір",
        "lang_label": "Тіл / Язык / Language",
        "nav": {
            "home": "Басты бет және жаңалықтар",
            "checker": "ҚР нормаларын тексеру",
            "scale": "Масштабтар",
            "materials": "Материалдар және смета",
            "assistant": "AI Design Assistant",
        },
        "hero_pill": "Planwise.ai • Сәулеттік каталог және жаңалықтар",
        "hero_title_before": "Сәулеттік идеялар мен ",
        "hero_title_accent": "жобалау трендтері",
        "hero_desc": (
            "Жаңалықтар мен сәулеттік тақырыптарды іздеп сүзгіден өткізіңіз. "
            "Жұмыс құралдары сол жақ бүйірлік мәзірде ашылады."
        ),
        "search_label": "Тақырып немесе жаңалық бойынша іздеу",
        "search_ph": "Мысалы: пергола, BIM, модуль, Алматы, инсоляция...",
        "popular_tags": ["Урбанистика", "BIM & ЖИ", "Модульдер", "ҚР нормалары", "Масштаб"],
        "news_title": "Таңдалған сәулет жаңалықтары мен карточкалары",
        "no_search_match": "Іздеу сұранысы бойынша жаңалық табылмады — басқа сөз жазып көріңіз.",
        "news": [
            (
                "urban",
                "Урбанистика • ҚР",
                "Желтоқсан 2026",
                "Қоғамдық кеңістіктерді температура ауытқуына бейімдеу",
                "Қазақстандағы абаттандыру жобаларында көлеңкелі перголалар, желден қорғайтын экрандар және еріген суды бұратын жабындар жиі қолданылады.",
            ),
            (
                "bim",
                "BIM және ЖИ",
                "Желтоқсан 2026",
                "Эскиз кезеңінде жоспарларды нормалармен жедел салыстыру",
                "ЖИ-көмекшілер эвакуация, инсоляция және сейсмикалық үйлесім қателерін BIM-ге бергенге дейін ертерек байқауға көмектеседі.",
            ),
            (
                "modules",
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
        "no_key": "GEMINI_API_KEY табылмады. Secrets немесе Environment Variables баптауына енгізіңіз.",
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
        "assistant_title": "AI Design Assistant — жобалаушы көмекшісі",
        "assistant_desc": (
            "Талдау нәтижесі немесе таңдалған аймақ бойынша сұрақ қойыңыз. "
            "Жүйе міндетті түрде үш бөлікті көрсетеді: мәселенің себебі, ықтимал шешім және оның шектеулері."
        ),
        "assistant_note": (
            "Маңызды айырмашылық: YOLO — визуалды нысандар мен аймақтарды тану моделі, ол сәулетші сияқты кеңес бермейді. "
            "AI Design Assistant үшін жобалау ережелерінің логикасы мен тілдік талдау қолданылады."
        ),
        "lbl_zone_ctx": "Талданатын аймақ / бөлме",
        "lbl_preset_q": "Дайын сұрақтар",
        "lbl_custom_q": "Немесе өз сұрағыңызды жазыңыз",
        "btn_ask": "Талдау жасау",
        "lbl_reason": "1. Мәселенің себебі",
        "lbl_solution": "2. Ықтимал шешім",
        "lbl_limits": "3. Шектеулері",
        "preset_questions": [
            "Неге бұл бөлме тиімсіз деп белгіленді?",
            "Кіреберісті қалай тиімді ұйымдастыруға болады?",
            "Қай бөлмені жұмыс орны ретінде пайдалануға болады?",
            "Есіктің ашылу бағытын өзгерту қандай артықшылық береді?",
        ],
        "zones": [
            "Room 9 / Кіреберіс және дәліз аймағы",
            "02.02 STUDIO (студия-бөлме)",
            "02.03 2B-1.1 (екі бөлмелі блок)",
            "CORRIDOR (ортақ дәліз)",
            "LIFT LOBBY (лифт холлы)",
        ],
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
    "ru": {
        "brand_sub": "Архитектурный интеллект • Нормы РК • Масштабы • Смета • AI Design Assistant",
        "menu_title": "Навигация",
        "lang_label": "Язык / Тіл / Language",
        "nav": {
            "home": "Главная и новости",
            "checker": "Проверка норм РК",
            "scale": "Масштабы",
            "materials": "Материалы и смета",
            "assistant": "AI Design Assistant",
        },
        "hero_pill": "Planwise.ai • Визуальный каталог и новости",
        "hero_title_before": "Архитектурные решения и ",
        "hero_title_accent": "тренды пространства",
        "hero_desc": (
            "Ищи новости и темы по ключевым словам — рабочие инструменты открываются через меню слева."
        ),
        "search_label": "Поиск по новостям и темам",
        "search_ph": "Например: пергола, BIM, модуль, инсоляция...",
        "popular_tags": ["Урбанистика", "BIM & ИИ", "Модули", "Нормы РК", "Масштабы"],
        "news_title": "Актуальные новости и карточки",
        "no_search_match": "По этому запросу ничего не найдено — попробуй другое слово.",
        "news": [
            (
                "urban",
                "Урбанистика • РК",
                "Декабрь 2026",
                "Адаптация общественных пространств к перепадам температур",
                "В проектах благоустройства в Казахстане всё чаще сочетают теневые перголы, ветрозащитные экраны и проницаемые покрытия для отвода талых и дождевых вод.",
            ),
            (
                "bim",
                "BIM и ИИ",
                "Декабрь 2026",
                "Автоматическая сверка планов с нормами на ранней стадии",
                "Использование ИИ-ассистентов на этапе эскиза помогает быстрее замечать ошибки эвакуации, инсоляции и сейсмической компоновки до передачи в BIM.",
            ),
            (
                "modules",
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
        "no_key": "Не найден GEMINI_API_KEY. Добавь его в Secrets или Environment Variables.",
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
        "assistant_title": "AI Design Assistant — помощник проектировщика",
        "assistant_desc": (
            "Задай вопрос по результатам анализа или выбранной зоне плана. "
            "Система всегда показывает три блока: причину проблемы, возможное решение и его ограничения."
        ),
        "assistant_note": (
            "Важное различие: YOLO — это модель распознавания визуальных объектов и зон, она не консультирует как архитектор. "
            "Для AI Design Assistant используется логика правил проектирования и языковая модель."
        ),
        "lbl_zone_ctx": "Зона / помещение на плане",
        "lbl_preset_q": "Быстрые вопросы",
        "lbl_custom_q": "Или напиши свой вопрос",
        "btn_ask": "Разобрать вопрос",
        "lbl_reason": "1. Причина проблемы",
        "lbl_solution": "2. Возможное решение",
        "lbl_limits": "3. Ограничения решения",
        "preset_questions": [
            "Неге бұл бөлме тиімсіз деп белгіленді? (Почему эта комната отмечена как неэффективная?)",
            "Кіреберісті қалай тиімді ұйымдастыруға болады? (Как эффективно организовать прихожую?)",
            "Қай бөлмені жұмыс орны ретінде пайдалануға болады? (Какую комнату лучше использовать под рабочее место?)",
            "Есіктің ашылу бағытын өзгерту қандай артықшылық береді? (Что даст изменение направления открывания двери?)",
        ],
        "zones": [
            "Room 9 / Входная и транзитная зона",
            "02.02 STUDIO (студия)",
            "02.03 2B-1.1 (двухкомнатный блок)",
            "CORRIDOR (общий коридор)",
            "LIFT LOBBY (лифтовый холл)",
        ],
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
    "en": {
        "brand_sub": "Architectural AI • KZ Codes • Scales • Cost Estimator • AI Design Assistant",
        "menu_title": "Navigation",
        "lang_label": "Language / Язык / Тіл",
        "nav": {
            "home": "Home & News",
            "checker": "KZ Code Check",
            "scale": "Scale Converter",
            "materials": "Materials & Cost",
            "assistant": "AI Design Assistant",
        },
        "hero_pill": "Planwise.ai • Visual Feed & News",
        "hero_title_before": "Architecture stories & ",
        "hero_title_accent": "spatial trends",
        "hero_desc": (
            "Search news and topics by keyword — open tools anytime from the sidebar menu on the left."
        ),
        "search_label": "Search news and topics",
        "search_ph": "Try: pergola, BIM, modular, daylighting...",
        "popular_tags": ["Urbanism", "BIM & AI", "Modular", "KZ Codes", "Scale"],
        "news_title": "Featured Architecture News & Cards",
        "no_search_match": "No news items match your query — try another keyword.",
        "news": [
            (
                "urban",
                "Urbanism • KZ",
                "December 2026",
                "Adapting Public Spaces to Temperature Swings",
                "Public realm projects in Kazakhstan increasingly pair shaded pergolas and wind screens with permeable surfaces for meltwater and rain runoff.",
            ),
            (
                "bim",
                "BIM & AI",
                "December 2026",
                "Early Code Checks Before Full BIM Modeling",
                "AI assistants during concept design help spot egress, daylighting, and seismic layout issues earlier before moving into detailed BIM.",
            ),
            (
                "modules",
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
        "no_key": "GEMINI_API_KEY is missing. Add it to Secrets or Environment Variables.",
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
        "assistant_title": "AI Design Assistant — Spatial Advisor",
        "assistant_desc": (
            "Ask a question about the layout analysis or a selected zone. "
            "The response always breaks down root cause, a possible design solution, and its constraints."
        ),
        "assistant_note": (
            "Key distinction: YOLO detects visual objects and zones on plans; it is not an architectural advisor. "
            "AI Design Assistant combines design rule logic with language reasoning."
        ),
        "lbl_zone_ctx": "Plan zone / room",
        "lbl_preset_q": "Sample questions",
        "lbl_custom_q": "Or type your own question",
        "btn_ask": "Analyze",
        "lbl_reason": "1. Root Cause of the Issue",
        "lbl_solution": "2. Possible Design Solution",
        "lbl_limits": "3. Constraints & Trade-offs",
        "preset_questions": [
            "Why is this room marked as inefficient? (Неге бұл бөлме тиімсіз деп белгіленді?)",
            "How can the entrance area be organized efficiently? (Кіреберісті қалай тиімді ұйымдастыруға болады?)",
            "Which room can serve as a workspace? (Қай бөлмені жұмыс орны ретінде пайдалануға болады?)",
            "What advantage does changing door swing direction provide? (Есіктің ашылу бағытын өзгерту қандай артықшылық береді?)",
        ],
        "zones": [
            "Room 9 / Entry & Transition Zone",
            "02.02 STUDIO",
            "02.03 2B-1.1 (two-bedroom unit)",
            "CORRIDOR (shared corridor)",
            "LIFT LOBBY",
        ],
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


@st.cache_data
def make_news_photo(kind: str) -> bytes:
    w, h = 640, 360
    img = Image.new("RGB", (w, h), (15, 23, 42))
    draw = ImageDraw.Draw(img)

    for x in range(0, w, 32):
        draw.line([(x, 0), (x, h)], fill=(26, 39, 64), width=1)
    for y in range(0, h, 32):
        draw.line([(0, y), (w, y)], fill=(26, 39, 64), width=1)

    if kind == "urban":
        draw.rectangle([90, 95, 550, 120], fill=(56, 189, 248))
        for x in range(120, 530, 55):
            draw.rectangle([x, 95, x + 14, 245], fill=(148, 163, 184))
            draw.polygon([(x, 245), (x + 14, 245), (x + 48, 305), (x + 34, 305)], fill=(30, 58, 95))
        draw.line([(60, 315), (580, 315)], fill=(34, 211, 238), width=3)
    elif kind == "bim":
        draw.rectangle([110, 75, 310, 265], outline=(56, 189, 248), width=3)
        draw.rectangle([330, 105, 530, 265], outline=(74, 222, 128), width=3)
        draw.line([(210, 75), (210, 265)], fill=(100, 116, 139), width=2)
        draw.line([(110, 175), (310, 175)], fill=(100, 116, 139), width=2)
        draw.ellipse([395, 145, 465, 215], outline=(251, 191, 36), width=3)
        draw.rectangle([110, 285, 530, 302], fill=(30, 41, 59))
        draw.rectangle([110, 285, 445, 302], fill=(56, 189, 248))
    else:
        blocks = [
            (115, 195, 225, 290, (56, 189, 248)),
            (235, 155, 345, 290, (99, 102, 241)),
            (355, 115, 465, 290, (34, 211, 238)),
            (475, 210, 535, 290, (74, 222, 128)),
        ]
        for x1, y1, x2, y2, col in blocks:
            draw.rectangle([x1, y1, x2, y2], fill=col)
            draw.rectangle([x1 + 8, y1 + 8, x2 - 8, y2 - 8], outline=(15, 23, 42), width=2)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def get_api_key() -> str | None:
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key
    try:
        return st.secrets.get("GEMINI_API_KEY")
    except Exception:
        return None


def build_design_triad(zone: str, question: str, lang: str) -> dict[str, str]:
    q_low = question.lower()

    is_entry = any(k in q_low for k in ["кіреберіс", "прихож", "entrance", "entry", "room 9", "кіру", "вход"])
    is_work = any(k in q_low for k in ["жұмыс", "рабоч", "workspace", "office", "кабинет", "оқу"])
    is_door = any(k in q_low for k in ["есік", "двер", "door", "ашылу", "открыван", "swing"])

    if lang == "kk":
        if is_door:
            return {
                "reason": (
                    f"«{zone}» аймағында есіктің ағымдағы ашылу бағыты өту жолының бір бөлігін жауып тұруы мүмкін "
                    "немесе жақын тұрған жиһазбен/ажыратқышпен қиылысады."
                ),
                "solution": (
                    "Есік жапқышының ілмегін немесе ашылу бағытын қозғалыс ағынына қарай (немесе бос қабырғаға қарай) "
                    "ауыстырып, өту жолындағы «өлі» аймақты азайту."
                ),
                "limits": (
                    "Өрт қауіпсіздігі мен эвакуация нормаларына қайшы келмеуі керек; көрші бөлмеге ашылғанда "
                    "өту ені (әдетте кемінде 800–900 мм) тарылмауы және қабырғаның көтергіштік/инженерлік тораптарына тимеуі қажет."
                ),
            }
        if is_entry:
            return {
                "reason": (
                    f"«{zone}» аймағында сыртқы киім, аяқ киім және транзит ағындары бір нүктеде тоғысса, "
                    "кеңістік тарылып, кір/лас аймақ ішкі бөлмелерге таралады."
                ),
                "solution": (
                    "Кіреберісті ашық/жабық шкаф, орындық және аяқ киім аймағымен аймақтау; "
                    "кір аймағын таза транзит жолынан бедер немесе еден жабыны арқылы ажырату."
                ),
                "limits": (
                    "Тар дәлізде терең шкафтар (600 мм) өту жолын бітеп тастауы мүмкін — тереңдігі 350–400 мм модульдерді "
                    "немесе жиналмалы шешімдерді қарастыру қажет."
                ),
            }
        if is_work:
            return {
                "reason": (
                    f"«{zone}» аймағында өтпелі қозғалыс көп болса немесе табиғи жарық/тыныштық жетіспесе, "
                    "ұзақ отырып жұмыс істеуге қолайсыз болады."
                ),
                "solution": (
                    "Үстелді табиғи жарық бүйірден (көбіне сол жақтан) түсетін тыныш бұрышқа орналастырып, "
                    "өтпелі жолдан бөлу және розеткалар мен жарықтандыруды жұмыс үстеліне бағыттау."
                ),
                "limits": (
                    "Терезе алдына үстел қою радиатор конвекциясын немесе терезені толық ашуды шектеуі мүмкін; "
                    "экранға тікелей түсетін күн сәулесі мен шағылысуды ескеру керек."
                ),
            }
        return {
            "reason": (
                f"«{zone}» бөлмесінің геометриясы, өтпелі жолдардың көптігі немесе пайдалы ауданның "
                "қатынасы функционалдық мақсатына толық сай келмеуі мүмкін."
            ),
            "solution": (
                "Функциясын нақтылап, жиһаз бен өту жолдарын қайта үйлестіру: артық дәлізді қысқартып, "
                "сақтау жүйесі мен жұмыс/демалыс аймақтарын нақты бөлу."
            ),
            "limits": (
                "Көтергіш қабырғаларды, стояктарды, желдету шахталарын және ҚР құрылыс нормаларындағы "
                "инсоляция, аудандастыру мен өрт қауіпсіздігі талаптарын бұзуға болмайды."
            ),
        }

    if lang == "en":
        if is_door:
            return {
                "reason": (
                    f"In '{zone}', the current door swing may overlap circulation clearance or collide with "
                    "adjacent furniture, switches, or circulation paths."
                ),
                "solution": (
                    "Re-orient the door swing toward a clear wall or along the circulation flow to free up "
                    "usable floor area near the threshold."
                ),
                "limits": (
                    "Must comply with egress and safety rules, preserve clear passage width, and avoid "
                    "clashing with structural walls, risers, or adjacent openings."
                ),
            }
        if is_entry:
            return {
                "reason": (
                    f"In '{zone}', when coat storage, footwear, and through-traffic overlap, tight pinch points "
                    "form and dirt/moisture can track inward."
                ),
                "solution": (
                    "Zone the entry with a seating bench, coat/shoe storage, and a distinct transition surface "
                    "separated from primary circulation."
                ),
                "limits": (
                    "Deep 600 mm wardrobes can choke narrow entryways; shallower storage (350–400 mm) or "
                    "recessed niches may be required to keep clear walkway width."
                ),
            }
        if is_work:
            return {
                "reason": (
                    f"In '{zone}', heavy circulation, glare, or noise exposure can reduce focus if a desk is "
                    "placed directly in a busy path."
                ),
                "solution": (
                    "Position the workstation in a quieter corner with side daylighting (ideally from the left "
                    "for right-handed writing) and dedicated task lighting."
                ),
                "limits": (
                    "Desks against windows can block radiators or window operation; monitor glare and acoustic "
                    "isolation from shared spaces must be checked."
                ),
            }
        return {
            "reason": (
                f"'{zone}' may be flagged due to awkward proportions, excessive circulation space, or low "
                "usable-to-total area ratio for its intended function."
            ),
            "solution": (
                "Clarify the room's primary function, reduce dead corridor space, and group storage and "
                "activity zones cleanly."
            ),
            "limits": (
                "Load-bearing walls, plumbing/ventilation shafts, and applicable building code requirements "
                "for daylighting, clearances, and safety limit structural changes."
            ),
        }

    if is_door:
        return {
            "reason": (
                f"В зоне «{zone}» текущее направление открывания двери может перекрывать проход или пересекаться "
                "с мебелью, выключателями и путями движения."
            ),
            "solution": (
                "Изменить направление открывания двери к свободной стене или с учётом логики движения, "
                "чтобы освободить полезную площадь у проёма."
            ),
            "limits": (
                "Нельзя нарушать требования безопасности и эвакуации, заужать проход ниже нормативного "
                "и затрагивать несущие конструкции или инженерные коммуникации."
            ),
        }
    if is_entry:
        return {
            "reason": (
                f"В зоне «{zone}» пересечение транзитного потока с хранением верхней одежды и обуви создаёт "
                "узкие места и перенос грязи/влаги вглубь помещения."
            ),
            "solution": (
                "Разделить грязную и чистую зоны покрытием, предусмотреть место для приседания, обувницу "
                "и компактное хранение без захламления прохода."
            ),
            "limits": (
                "Глубокие шкафы (600 мм) в узкой прихожей мешают проходу — лучше использовать неглубокие "
                "системы (350–400 мм) или ниши с сохранением ширины прохода."
            ),
        }
    if is_work:
        return {
            "reason": (
                f"В зоне «{zone}» транзит людей, шум или неудобный свет мешают сосредоточиться, если рабочее "
                "место стоит на пути движения."
            ),
            "solution": (
                "Вынести рабочий стол в более спокойный угол с боковым дневным светом (желательно слева) "
                "и добавить локальный свет и розетки."
            ),
            "limits": (
                "Стол у окна может перекрывать радиатор или створку, а яркое солнце — давать блики на экран; "
                "важно учесть акустику и минимальные проходы."
            ),
        }
    return {
        "reason": (
            f"Помещение/зона «{zone}» может считаться неэффективной из-за непропорциональной геометрии, "
            "избытка транзитных метров или низкой полезной площади под заявленную функцию."
        ),
        "solution": (
            "Уточнить сценарий использования зоны, сократить лишние проходы и сгруппировать хранение "
            "и функциональные зоны компактнее."
        ),
        "limits": (
            "Любые перепланировки ограничены несущими стенами, стояками, вентканалами и нормами РК "
            "по инсоляции, габаритам и безопасности."
        ),
    }


if "lang" not in st.session_state:
    st.session_state.lang = "kk"

if "page" not in st.session_state:
    st.session_state.page = "home"

if "prices" not in st.session_state:
    st.session_state.prices = dict(DEFAULT_PRICES)

if "included" not in st.session_state:
    st.session_state.included = {k: True for k in DEFAULT_PRICES}
    st.session_state.included["ceiling_paint"] = False

if "assistant_question" not in st.session_state:
    st.session_state.assistant_question = TEXTS[st.session_state.lang]["preset_questions"][0]

with st.sidebar:
    st.markdown("### Planwise.ai")
    lang_choice = st.selectbox(
        TEXTS[st.session_state.lang]["lang_label"],
        options=LANG_ORDER,
        index=LANG_ORDER.index(st.session_state.lang),
        format_func=lambda x: LANG_LABELS[x],
    )
    if lang_choice != st.session_state.lang:
        st.session_state.lang = lang_choice
        st.session_state.assistant_question = TEXTS[lang_choice]["preset_questions"][0]
        st.rerun()

    st.divider()
    st.caption(TEXTS[st.session_state.lang]["menu_title"])

    nav_keys = ["home", "checker", "scale", "materials", "assistant"]
    nav_choice = st.radio(
        label="",
        options=nav_keys,
        index=nav_keys.index(st.session_state.page),
        format_func=lambda k: TEXTS[st.session_state.lang]["nav"][k],
        label_visibility="collapsed",
    )
    if nav_choice != st.session_state.page:
        st.session_state.page = nav_choice
        st.rerun()

tr = TEXTS[st.session_state.lang]
page = st.session_state.page

# 1. БАСТЫ БЕТ — в стиле Flaticon: поиск по центру, теги и карточки новостей с фото
if page == "home":
    st.markdown(
        f"""
        <div class="flaticon-hero">
            <div class="flaticon-badge">{tr["hero_pill"]}</div>
            <div class="flaticon-title">{tr["hero_title_before"]}<span>{tr["hero_title_accent"]}</span></div>
            <p class="flaticon-sub">{tr["hero_desc"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, search_col, _ = st.columns([1, 2.4, 1])
    with search_col:
        query = st.text_input(
            tr["search_label"],
            placeholder=tr["search_ph"],
            label_visibility="collapsed",
        ).strip().lower()

        pills_html = "".join(
            f'<span class="tag-pill">{tag}</span>' for tag in tr["popular_tags"]
        )
        st.markdown(f'<div class="tag-row">{pills_html}</div>', unsafe_allow_html=True)

    st.divider()
    st.subheader(tr["news_title"])

    filtered_news = [
        item
        for item in tr["news"]
        if not query
        or query in item[1].lower()
        or query in item[3].lower()
        or query in item[4].lower()
    ]

    if not filtered_news:
        st.info(tr["no_search_match"])
    else:
        cols = st.columns(3)
        for idx, (photo_kind, tag, date_str, title, body) in enumerate(filtered_news):
            with cols[idx % 3]:
                with st.container(border=True):
                    st.image(make_news_photo(photo_kind), use_container_width=True)
                    st.caption(f"{tag} • {date_str}")
                    st.markdown(f"**{title}**")
                    st.write(body)

# 2. ҚР НОРМАЛАРЫН ТЕКСЕРУ
elif page == "checker":
    st.header("Planwise.ai")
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

# 3. МАСШТАБТАР
elif page == "scale":
    st.header("Planwise.ai")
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

# 4. МАТЕРИАЛДАР ЖӘНЕ СМЕТА
elif page == "materials":
    st.header("Planwise.ai")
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

    df = pd.DataFrame(
        [
            {
                tr["col_take"]: st.session_state.included[mat_id],
                tr["col_name"]: tr["mat_names"][mat_id],
                tr["col_basis"]: f"{tr['basis_labels'][basis]} ({unit_str})",
                tr["col_qty"]: round(
                    {"floor": floor_area, "perimeter": perimeter, "wall_net": wall_net}[basis] * factor,
                    2,
                ),
                tr["col_price"]: float(st.session_state.prices[mat_id]),
            }
            for mat_id, (basis, unit_str) in MATERIAL_BASIS.items()
        ]
    )

    edited_df = st.data_editor(
        df,
        hide_index=True,
        use_container_width=True,
        disabled=[tr["col_name"], tr["col_basis"], tr["col_qty"]],
    )

    total_sum = 0.0
    for i, mat_id in enumerate(MATERIAL_BASIS.keys()):
        is_inc = bool(edited_df.loc[i, tr["col_take"]])
        new_price = max(0.0, float(edited_df.loc[i, tr["col_price"]] or 0.0))
        st.session_state.included[mat_id] = is_inc
        st.session_state.prices[mat_id] = new_price
        if is_inc:
            total_sum += float(edited_df.loc[i, tr["col_qty"]]) * new_price

    tot_col, reset_col = st.columns([3, 1])
    with tot_col:
        st.metric(tr["total_label"], f"{total_sum:,.0f} {currency}".replace(",", " "))
    with reset_col:
        if st.button(tr["btn_reset"]):
            st.session_state.prices = dict(DEFAULT_PRICES)
            st.rerun()

# 5. AI DESIGN ASSISTANT
elif page == "assistant":
    st.header("Planwise.ai")
    st.subheader(tr["assistant_title"])
    st.caption(tr["assistant_desc"])
    st.info(tr["assistant_note"])

    selected_zone = st.selectbox(tr["lbl_zone_ctx"], tr["zones"])

    preset_choice = st.selectbox(tr["lbl_preset_q"], tr["preset_questions"])
    if st.button("↵ " + tr["lbl_preset_q"]):
        st.session_state.assistant_question = preset_choice

    question_text = st.text_area(
        tr["lbl_custom_q"],
        value=st.session_state.assistant_question,
        height=85,
    )
    st.session_state.assistant_question = question_text

    if st.button(tr["btn_ask"], type="primary"):
        triad = build_design_triad(selected_zone, question_text, st.session_state.lang)
        col_r, col_s, col_l = st.columns(3)

        with col_r:
            st.markdown(
                f"""
                <div class="triad-card triad-reason">
                    <div style="font-weight:800; color:#f87171; margin-bottom:8px;">{tr["lbl_reason"]}</div>
                    <div style="color:#e2e8f0; font-size:14px;">{triad["reason"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col_s:
            st.markdown(
                f"""
                <div class="triad-card triad-solution">
                    <div style="font-weight:800; color:#4ade80; margin-bottom:8px;">{tr["lbl_solution"]}</div>
                    <div style="color:#e2e8f0; font-size:14px;">{triad["solution"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col_l:
            st.markdown(
                f"""
                <div class="triad-card triad-limits">
                    <div style="font-weight:800; color:#fbbf24; margin-bottom:8px;">{tr["lbl_limits"]}</div>
                    <div style="color:#e2e8f0; font-size:14px;">{triad["limits"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
