import streamlit as st
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

# =====================================
# НАСТРОЙКИ
# =====================================

st.set_page_config(
    page_title="WEI AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

SYSTEM_PROMPT = (
    "Ты — WEI AI, умный, точный и дружелюбный ассистент. "
    "Отвечай на русском языке, структурируй мысли, проверяй логику "
    "и при необходимости давай примеры кода."
)

# =====================================
# СТИЛИ (ПЛАВНОСТЬ + ТВОЯ ПАЛИТРА)
# =====================================

st.markdown(
    """
<style>
:root {
    --bg: #17191D;
    --panel: #25282E;
    --element: #454A53;
    --accent: #B9BEC8;
    --text: #E7E9ED;
    --border: #353941;
}

@keyframes fadeSlideUp {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.stApp {
    background: radial-gradient(circle at 50% -10%, #262b35 0%, var(--bg) 55%);
    color: var(--text);
}

html, body, [class*="css"] {
    font-family: Inter, "Segoe UI", sans-serif;
    scroll-behavior: smooth;
}

header[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer {
    visibility: hidden;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: var(--bg);
    border-right: 1px solid var(--border);
    min-width: 260px;
    max-width: 260px;
}

section[data-testid="stSidebar"] > div {
    padding: 18px 13px;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span {
    color: var(--text);
}

section[data-testid="stSidebar"] .stButton button {
    background: transparent;
    color: var(--text);
    border: 1px solid transparent;
    border-radius: 10px;
    text-align: left;
    min-height: 42px;
    transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), background 0.22s ease, border-color 0.22s ease;
}

section[data-testid="stSidebar"] .stButton button:hover {
    background: var(--panel);
    border-color: var(--element);
    transform: translateX(2px);
}

/* MAIN */
.main .block-container {
    max-width: 1020px;
    padding-top: 2.5rem;
    padding-bottom: 6rem;
    animation: fadeSlideUp 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}

h1, h2, h3 {
    color: var(--text) !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em;
}

/* BUTTONS */
.stButton > button {
    background: var(--panel);
    color: var(--text);
    border: 1px solid var(--element);
    border-radius: 12px;
    min-height: 44px;
    font-weight: 600;
    transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), background 0.22s ease, border-color 0.22s ease;
}

.stButton > button:hover {
    background: var(--element);
    border-color: var(--accent);
    color: #FFFFFF;
    transform: translateY(-1px);
}

/* INPUTS */
.stTextInput input,
.stChatInput textarea {
    background: var(--panel) !important;
    color: var(--text) !important;
    border: 1px solid var(--element) !important;
    border-radius: 14px !important;
}

div[data-testid="stChatInput"] {
    background: var(--panel);
    border: 1px solid var(--element);
    border-radius: 17px;
    backdrop-filter: blur(10px);
}

/* MESSAGES */
div[data-testid="stChatMessage"] {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 14px 16px;
    margin-bottom: 12px;
    animation: fadeSlideUp 0.3s cubic-bezier(0.22, 1, 0.36, 1);
}

/* SELECT */
div[data-baseweb="select"] > div {
    background: var(--panel);
    border-color: var(--element);
    color: var(--text);
}

hr {
    border-color: var(--border);
}

::-webkit-scrollbar {
    width: 7px;
}

::-webkit-scrollbar-thumb {
    background: var(--element);
    border-radius: 10px;
}
</style>
""",
    unsafe_allow_html=True,
)

# =====================================
# СОСТОЯНИЕ СЕССИИ
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "history" not in st.session_state:
    st.session_state.history = []

if "mode" not in st.session_state:
    st.session_state.mode = "chat"


def build_gigachat_messages(history_msgs, user_prompt):
    msgs = [Messages(role=MessagesRole.SYSTEM, content=SYSTEM_PROMPT)]
    for m in history_msgs[-16:]:
        role = (
            MessagesRole.USER
            if m["role"] == "user"
            else MessagesRole.ASSISTANT
        )
        msgs.append(Messages(role=role, content=m["content"]))
    msgs.append(Messages(role=MessagesRole.USER, content=user_prompt))
    return msgs


# =====================================
# САЙДБАР
# =====================================

with st.sidebar:
    st.markdown("<h2 style='margin-bottom:20px;'>✦ WEI AI</h2>", unsafe_allow_html=True)

    search = st.text_input(
        "Поиск по истории",
        placeholder="Поиск по истории",
        label_visibility="collapsed",
    )

    model_name = st.selectbox(
        "Модель",
        ["GigaChat", "GigaChat-Pro", "GigaChat-Max"],
        index=0,
    )

    temperature = st.slider("Температура", 0.0, 1.2, 0.4, 0.1)

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("◉  Новый чат", use_container_width=True):
        st.session_state.messages = []
        st.session_state.mode = "chat"
        st.rerun()

    if st.button("▧  Новое изображение", use_container_width=True):
        st.session_state.mode = "image"
        st.rerun()

    if st.button("▤  Новый документ", use_container_width=True):
        st.session_state.mode = "document"
        st.rerun()

    if st.button("▣  Новая презентация", use_container_width=True):
        st.session_state.mode = "presentation"
        st.rerun()

    st.markdown("---")
    st.markdown("<p style='font-size:11px;color:#B9BEC8;'>НЕДАВНИЕ</p>", unsafe_allow_html=True)

    for i, item in enumerate(reversed(st.session_state.history[-15:])):
        if not search or search.lower() in item.lower():
            if st.button(f"✧  {item[:26]}", key=f"history_{i}", use_container_width=True):
                st.toast("История отображается как список запросов текущей сессии.")

# =====================================
# ДРУГИЕ РЕЖИМЫ
# =====================================

if st.session_state.mode != "chat":
    st.markdown("# ✦ WEI AI")
    st.info("Этот режим пока в разработке. Сейчас доступен текстовый чат с GigaChat.")
    if st.button("Вернуться в чат"):
        st.session_state.mode = "chat"
        st.rerun()
    st.stop()

# =====================================
# ПРИВЕТСТВЕННЫЙ ЭКРАН
# =====================================

if not st.session_state.messages:
    st.markdown(
        """
        <div style="text-align:center; padding-top:88px; padding-bottom:24px;">
            <div style="font-size:36px; color:#B9BEC8; margin-bottom:12px;">✧</div>
            <div style="font-size:12px; letter-spacing:3.5px; color:#B9BEC8; font-weight:700;">WEI AI</div>
            <h1 style="font-size:40px; margin-top:10px;">Чем займёмся?</h1>
            <p style="color:#B9BEC8; font-size:15px; max-width:540px; margin:0 auto;">
                Задай вопрос, попроси разобрать задачу или написать код — отвечу с учётом контекста диалога.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# =====================================
# ИСТОРИЯ СООБЩЕНИЙ
# =====================================

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# =====================================
# ВВОД И ЗАПРОС К GIGACHAT
# =====================================

prompt = st.chat_input("Напишите сообщение...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    if not st.session_state.history or st.session_state.history[-1] != prompt:
        st.session_state.history.append(prompt)

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            credentials = st.secrets["CREDENTIALS"]
            scope = st.secrets.get("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")

            with st.spinner("Думаю..."):
                with GigaChat(
                    credentials=credentials,
                    scope=scope,
                    model=model_name,
                    verify_ssl_certs=False,
                ) as giga:
                    chat = Chat(
                        messages=build_gigachat_messages(
                            st.session_state.messages[:-1], prompt
                        ),
                        temperature=temperature,
                    )
                    response = giga.chat(chat)
                    answer = response.choices[0].message.content

            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as error:
            st.error("Не удалось получить ответ от GigaChat. Проверь Secrets и подключение.")
            st.caption(str(error))
