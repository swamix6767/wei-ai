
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
    initial_sidebar_state="expanded"
)

# =====================================
# ЦВЕТОВАЯ ПАЛИТРА
# =====================================

BG = "#17191D"
PANEL = "#25282E"
ELEMENT = "#454A53"
ACCENT = "#B9BEC8"
TEXT = "#E7E9ED"

# =====================================
# CSS
# =====================================

st.markdown("""
<style>

:root {
    --bg: #17191D;
    --panel: #25282E;
    --element: #454A53;
    --accent: #B9BEC8;
    --text: #E7E9ED;
    --border: #353941;
}

.stApp {
    background: var(--bg);
    color: var(--text);
}

html, body, [class*="css"] {
    font-family: Inter, "Segoe UI", sans-serif;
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
    transition: 0.2s;
}

section[data-testid="stSidebar"] .stButton button:hover {
    background: var(--panel);
    border-color: var(--element);
}

/* MAIN */

.main .block-container {
    max-width: 1050px;
    padding-top: 3rem;
    padding-bottom: 6rem;
}

/* HEADINGS */

h1, h2, h3 {
    color: var(--text) !important;
    font-weight: 700 !important;
}

/* BUTTONS */

.stButton > button {
    background: var(--panel);
    color: var(--text);
    border: 1px solid var(--element);
    border-radius: 12px;
    min-height: 44px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background: var(--element);
    border-color: var(--accent);
    color: white;
}

/* INPUT */

.stTextInput input,
.stChatInput textarea {
    background: var(--panel) !important;
    color: var(--text) !important;
    border: 1px solid var(--element) !important;
    border-radius: 14px !important;
}

/* CHAT INPUT */

div[data-testid="stChatInput"] {
    background: var(--panel);
    border: 1px solid var(--element);
    border-radius: 17px;
}

/* CHAT MESSAGES */

div[data-testid="stChatMessage"] {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 15px;
    margin-bottom: 12px;
}

/* CARDS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 15px;
    transition: 0.2s;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: var(--accent);
}

/* SELECT */

div[data-baseweb="select"] > div {
    background: var(--panel);
    border-color: var(--element);
    color: var(--text);
}

/* DIVIDER */

hr {
    border-color: var(--border);
}

/* SCROLLBAR */

::-webkit-scrollbar {
    width: 7px;
}

::-webkit-scrollbar-thumb {
    background: var(--element);
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# SESSION STATE
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "history" not in st.session_state:
    st.session_state.history = []

if "mode" not in st.session_state:
    st.session_state.mode = "chat"


# =====================================
# SIDEBAR
# =====================================

with st.sidebar:

    st.markdown(
        "<h2 style='margin-bottom:25px;'>✦ WEI AI</h2>",
        unsafe_allow_html=True
    )

    search = st.text_input(
        "⌕",
        placeholder="Поиск по истории",
        label_visibility="collapsed"
    )

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("◉  Новый чат", use_container_width=True):
        st.session_state.messages = []
        st.session_state.mode = "chat"
        st.rerun()

    if st.button("▧  Новое изображение",
                 use_container_width=True):
        st.session_state.mode = "image"
        st.rerun()

    if st.button("▤  Новый документ",
                 use_container_width=True):
        st.session_state.mode = "document"
        st.rerun()

    if st.button("▣  Новая презентация",
                 use_container_width=True):
        st.session_state.mode = "presentation"
        st.rerun()

    st.markdown("---")

    st.markdown(
        "<p style='font-size:11px;color:#B9BEC8;'>НЕДАВНИЕ</p>",
        unsafe_allow_html=True
    )

    for i, item in enumerate(st.session_state.history):
        if not search or search.lower() in item.lower():
            if st.button(
                "✧  " + item[:25],
                key=f"history_{i}",
                use_container_width=True
            ):
                st.info("История пока отображается только как список.")

    st.markdown("<br>" * 5, unsafe_allow_html=True)
    st.markdown("---")

    st.markdown("◈  Баланс")
    st.markdown("☰  Ещё...")


# =====================================
# РЕЖИМЫ РАБОТЫ
# =====================================

if st.session_state.mode != "chat":

    st.markdown("# ✦ WEI AI")

    st.info(
        "Этот режим пока не подключён. "
        "Сейчас доступен текстовый чат с GigaChat."
    )

    if st.button("Вернуться в чат"):
        st.session_state.mode = "chat"
        st.rerun()

    st.stop()


# =====================================
# ПРИВЕТСТВЕННАЯ СТРАНИЦА
# =====================================

if not st.session_state.messages:

    st.markdown(
        """
        <div style="
            text-align:center;
            padding-top:100px;
            padding-bottom:25px;
        ">
            <div style="
                font-size:35px;
                color:#B9BEC8;
                margin-bottom:15px;
            ">✧</div>

            <div style="
                font-size:12px;
                letter-spacing:3px;
                color:#B9BEC8;
                font-weight:700;
            ">WEI AI</div>

            <h1 style="
                font-size:38px;
                margin-top:12px;
            ">Чем займёмся?</h1>

            <p style="
                color:#B9BEC8;
                font-size:15px;
            ">
                Сформулируйте задачу своими словами —
                помогу найти ответ, написать текст или придумать идею.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button(
            "▧  Создать изображение  ↗",
            use_container_width=True
        ):
            st.session_state.mode = "image"
            st.rerun()

    with col2:
        if st.button(
            "▤  Создать документ  ↗",
            use_container_width=True
        ):
            st.session_state.mode = "document"
            st.rerun()

    with col3:
        if st.button(
            "▣  Создать презентацию  ↗",
            use_container_width=True
        ):
            st.session_state.mode = "presentation"
            st.rerun()


# =====================================
# ОТОБРАЖЕНИЕ СООБЩЕНИЙ
# =====================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# =====================================
# ПОЛЕ ВВОДА
# =====================================

prompt = st.chat_input("Напишите сообщение...")


# =====================================
# ОТПРАВКА В GIGACHAT
# =====================================

if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    if not st.session_state.history or (
        st.session_state.history[-1] != prompt
    ):
        st.session_state.history.append(prompt)

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        try:

            credentials = st.secrets["CREDENTIALS"]

            with GigaChat(
                credentials=credentials,
                verify_ssl_certs=False
            ) as giga:

                chat = Chat(
                    messages=[
                        Messages(
                            role=MessagesRole.USER,
                            content=prompt
                        )
                    ]
                )

                response = giga.chat(chat)

                answer = response.choices[0].message.content

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

        except Exception as error:

            st.error(
                "Не удалось получить ответ от AI. "
                "Проверьте настройки подключения GigaChat."
            )

            st.caption(str(error))
