
st.markdown("""
<style>

/* ===== ОСНОВНАЯ ПАЛИТРА ===== */
:root {
    --bg: #17191D;
    --panel: #25282E;
    --element: #454A53;
    --accent: #B9BEC8;
    --text: #E7E9ED;
    --border: #353941;
}

/* ===== ГЛАВНЫЙ ФОН ===== */
.stApp {
    background: var(--bg) !important;
    color: var(--text) !important;
}

html, body, [class*="css"] {
    font-family: 'Inter', 'Segoe UI', sans-serif;
    color: var(--text);
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

#MainMenu, footer {
    visibility: hidden;
}

/* ===== БОКОВАЯ ПАНЕЛЬ ===== */
section[data-testid="stSidebar"] {
    background: var(--bg) !important;
    border-right: 1px solid var(--border) !important;
    min-width: 260px !important;
    max-width: 260px !important;
}

section[data-testid="stSidebar"] > div {
    padding: 16px 12px;
}

/* Разделитель */
section[data-testid="stSidebar"] hr {
    border-color: var(--border);
    margin: 14px 0;
}

/* Текст боковой панели */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: var(--text) !important;
    font-size: 14px;
}

/* Кнопки боковой панели */
section[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    color: var(--text) !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    text-align: left !important;
    justify-content: flex-start !important;
    min-height: 42px;
    padding: 8px 12px !important;
    transition: all 0.2s ease;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: var(--panel) !important;
    border-color: var(--element) !important;
}

/* Поле поиска в панели */
section[data-testid="stSidebar"] input {
    background: var(--panel) !important;
    color: var(--text) !important;
    border: 1px solid var(--element) !important;
    border-radius: 22px !important;
}

/* ===== ЦЕНТРАЛЬНАЯ ОБЛАСТЬ ===== */
.main .block-container {
    max-width: 1100px !important;
    padding-top: 4rem !important;
    padding-bottom: 7rem !important;
}

/* Заголовки */
h1, h2, h3 {
    color: var(--text) !important;
    font-weight: 700 !important;
    letter-spacing: -0.7px;
}

/* Обычный текст */
.stMarkdown p {
    color: var(--text);
}

/* ===== КАРТОЧКИ ===== */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--panel) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    transition: all 0.2s ease;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: var(--accent) !important;
    transform: translateY(-2px);
}

/* ===== КНОПКИ ===== */
.stButton > button {
    background: var(--panel) !important;
    color: var(--text) !important;
    border: 1px solid var(--element) !important;
    border-radius: 12px !important;
    min-height: 44px;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
}

.stButton > button:hover {
    background: var(--element) !important;
    border-color: var(--accent) !important;
    color: white !important;
}

/* ===== ПОЛЕ ВВОДА ===== */
.stTextInput input,
.stTextArea textarea,
.stChatInput textarea {
    background: var(--panel) !important;
    color: var(--text) !important;
    border: 1px solid var(--element) !important;
    border-radius: 14px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 1px var(--accent) !important;
}

/* Нижнее поле чата */
div[data-testid="stChatInput"] {
    background: var(--panel) !important;
    border: 1px solid var(--element) !important;
    border-radius: 18px !important;
    box-shadow: 0 5px 25px rgba(0,0,0,0.25);
}

div[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: var(--text) !important;
}

/* ===== СООБЩЕНИЯ ЧАТА ===== */
div[data-testid="stChatMessage"] {
    background: var(--panel) !important;
    border: 1px solid var(--border);
    border-radius: 16px !important;
    padding: 16px !important;
    margin-bottom: 12px;
}

/* ===== ВЫПАДАЮЩИЕ СПИСКИ ===== */
div[data-baseweb="select"] > div {
    background: var(--panel) !important;
    border-color: var(--element) !important;
    border-radius: 12px !important;
    color: var(--text) !important;
}

div[role="listbox"] {
    background: var(--panel) !important;
}

/* ===== ИКОНКИ ===== */
[data-testid="stSidebar"] svg {
    color: var(--accent) !important;
}

/* ===== СКРОЛЛБАР ===== */
::-webkit-scrollbar {
    width: 7px;
}

::-webkit-scrollbar-track {
    background: var(--bg);
}

::-webkit-scrollbar-thumb {
    background: var(--element);
    border-radius: 10px;
}

/* ===== АНИМАЦИИ ===== */
@keyframes appear {
    from {
        opacity: 0;
        transform: translateY(8px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.main .block-container {
    animation: appear 0.4s ease;
}

/* ===== МОБИЛЬНАЯ ВЕРСИЯ ===== */
@media (max-width: 768px) {
    section[data-testid="stSidebar"] {
        min-width: 250px !important;
    }

    .main .block-container {
        padding: 1.5rem 1rem 6rem !important;
    }
}

</style>
""", unsafe_allow_html=True)
