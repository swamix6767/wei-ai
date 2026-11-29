import asyncio
import html
from datetime import datetime
import streamlit as st
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole
from pypdf import PdfReader
from docx import Document

st.set_page_config(
    page_title="Wei AI — Graphite Edition",
    page_icon="⚪",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CREDENTIALS = st.secrets["CREDENTIALS"]

st.markdown(
    """
    <style>
    .stApp {
        background-color: #17191D;
        color: #E7E9ED;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    section[data-testid="stSidebar"] {
        background-color: #25282E !important;
        border-right: 1px solid #454A53;
    }
    .block-container {
        max-width: 860px !important;
        padding-top: 2.5rem !important;
        padding-bottom: 3rem !important;
    }
    .silver-orb {
        width: 72px;
        height: 72px;
        margin: 0 auto 1.2rem auto;
        border-radius: 50%;
        background: radial-gradient(circle at 30% 28%, #E7E9ED 0%, #B9BEC8 32%, #454A53 72%, #17191D 100%);
        box-shadow: 0 0 28px rgba(185, 190, 200, 0.22), inset 0 0 14px rgba(231, 233, 237, 0.35);
        border: 1px solid rgba(185, 190, 200, 0.35);
    }
    .welcome-title {
        text-align: center;
        font-size: 2.35rem;
        font-weight: 700;
        color: #E7E9ED;
        margin-bottom: 0.4rem;
        letter-spacing: -0.02em;
    }
    .welcome-sub {
        text-align: center;
        font-size: 1rem;
        color: #B9BEC8;
        margin-bottom: 2.2rem;
    }
    div[data-testid="column"] .stButton > button {
        width: 100%;
        height: 115px;
        background-color: #25282E !important;
        border: 1px solid #454A53 !important;
        border-radius: 16px !important;
        color: #E7E9ED !important;
        text-align: left !important;
        padding: 16px 18px !important;
        transition: all 0.22s ease !important;
        box-shadow: 0 4px 18px rgba(0, 0, 0, 0.3);
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    div[data-testid="column"] .stButton > button:hover {
        border-color: #B9BEC8 !important;
        background-color: #2D3139 !important;
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
    }
    .chat-row {
        display: flex;
        margin-bottom: 14px;
    }
    .user-row {
        justify-content: flex-end;
    }
    .bot-row {
        justify-content: flex-start;
    }
    .bubble {
        max-width: 80%;
        padding: 14px 18px;
        border-radius: 18px;
        font-size: 0.96rem;
        line-height: 1.55;
        word-wrap: break-word;
    }
    .user-bubble {
        background-color: #454A53;
        color: #E7E9ED;
        border: 1px solid rgba(185, 190, 200, 0.35);
        border-bottom-right-radius: 4px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
    }
    .bot-bubble {
        background-color: #25282E;
        color: #E7E9ED;
        border: 1px solid #454A53;
        border-bottom-left-radius: 4px;
    }
    .sender-label {
        font-size: 0.74rem;
        font-weight: 600;
        margin-bottom: 5px;
        color: #B9BEC8;
        letter-spacing: 0.02em;
    }
    div[data-testid="stForm"] {
        background-color: #25282E;
        border: 1px solid #454A53;
        border-radius: 18px;
        padding: 14px 16px;
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.35);
        margin-top: 1.2rem;
    }
    .stTextInput > div > div > input {
        background-color: transparent !important;
        color: #E7E9ED !important;
        border: none !important;
        font-size: 1rem !important;
    }
    div[data-testid="stFormSubmitButton"] > button {
        background-color: #B9BEC8 !important;
        color: #17191D !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.45rem 1.2rem !important;
        font-weight: 700 !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stFormSubmitButton"] > button:hover {
        background-color: #E7E9ED !important;
        box-shadow: 0 0 14px rgba(231, 233, 237, 0.35) !important;
    }
    div[data-testid="stExpander"] {
        background-color: #25282E !important;
        border: 1px solid #454A53 !important;
        border-radius: 14px !important;
        margin-top: 0.8rem;
        color: #E7E9ED !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "doc_text" not in st.session_state:
    st.session_state.doc_text = ""
if "doc_name" not in st.session_state:
    st.session_state.doc_name = ""


def extract_text_from_file(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    if name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")
    elif name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)
    elif name.endswith(".docx"):
        doc = Document(uploaded_file)
        return "\n".join(p.text for p in doc.paragraphs)
    return ""


QUIZ_PROMPT = (
    "Ты — интерактивный репетитор Wei. Проводи тест по теме или загруженному документу. "
    "Задавай СТРОГО ПО ОДНОМУ вопросу за раз с вариантами А, Б, В, Г. "
    "После ответа ученика разбери его и задай следующий. После 5 вопросов поставь оценку от 2 до 5."
)

system_prompts = {
    "Дружелюбный помощник": "Ты — интеллектуальный ассистент Wei AI. Отвечай понятно, красиво и по делу на русском языке.",
    "Учитель (объясняет просто)": "Ты — терпеливый школьный учитель по имени Wei. Объясняй сложные темы простыми словами.",
    "Тренажёр / Викторина": QUIZ_PROMPT,
    "Строгий эксперт": "Ты — эксперт по имени Wei. Отвечай максимально точно, структурированно и кратко.",
}

with st.sidebar:
    st.markdown("### ⚪ Wei AI")
    if st.button("➕ Новый чат", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.markdown("---")
    model = st.selectbox("Модель нейросети:", ["GigaChat-2", "GigaChat-2-Pro", "GigaChat-2-Max"])
    role_mode = st.selectbox("Режим ассистента:", list(system_prompts.keys()))
    st.markdown("---")
    st.caption(f"💬 Сообщений в сессии: {len(st.session_state.messages)}")
    if st.session_state.messages:
        chat_lines = [
            f"[{'Пользователь' if m['role'] == 'user' else 'Wei AI'}]:\n{m['content']}\n"
            for m in st.session_state.messages
        ]
        st.download_button(
            label="📥 Скачать диалог (.txt)",
            data="\n".join(chat_lines).encode("utf-8"),
            file_name=f"wei_chat_{datetime.now().strftime('%H%M')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    st.markdown("---")
    st.caption("Wei AI • Graphite Edition\nPowered by GigaChat-2")


def ask_wei(user_text: str, custom_system: str = None):
    st.session_state.messages.append({"role": "user", "content": user_text})
    base_instruction = custom_system if custom_system else system_prompts[role_mode]
    if st.session_state.doc_text:
        base_instruction += (
            f"\n\nДокумент «{st.session_state.doc_name}»:\n---\n{st.session_state.doc_text}\n---"
        )
    giga_messages = [Messages(role=MessagesRole.SYSTEM, content=base_instruction)]
    for m in st.session_state.messages:
        role = MessagesRole.USER if m["role"] == "user" else MessagesRole.ASSISTANT
        giga_messages.append(Messages(role=role, content=m["content"]))

    with st.spinner("Wei анализирует запрос..."):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            with GigaChat(credentials=CREDENTIALS, model=model, verify_ssl_certs=False) as giga:
                response = giga.chat(Chat(messages=giga_messages))
                answer = next(iter(response.choices)).message.content
        except Exception as e:
            answer = f"Произошла ошибка: {e}"

    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()


if not st.session_state.messages:
    st.markdown(
        """
        <div class="silver-orb"></div>
        <div class="welcome-title">Добро пожаловать в Wei AI</div>
        <div class="welcome-sub">Интеллектуальный ассистент для учёбы, анализа документов и подготовки к экзаменам.</div>
        """,
        unsafe_allow_html=True,
    )
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("</> Объясни код\n\n«Напиши игру Угадай число на Python с комментариями»"):
            ask_wei("Напиши простую игру 'Угадай число' на Python с комментариями для новичка.")
    with col2:
        if st.button("🎯 Пройти викторину\n\n«Проверь мои знания по информатике из 5 вопросов»"):
            ask_wei("Начни тест по информатике из 5 вопросов. Задай первый вопрос!", custom_system=QUIZ_PROMPT)
    with col3:
        if st.button("✨ Генерация идей\n\n«Составь план подготовки к экзамену за 2 недели»"):
            ask_wei("Составь короткий и эффективный план подготовки к экзамену за 2 недели.")

for message in st.session_state.messages:
    safe_text = html.escape(message["content"]).replace("\n", "<br>")
    if message["role"] == "user":
        st.markdown(
            f'<div class="chat-row user-row"><div class="bubble user-bubble">'
            f'<div class="sender-label">Вы</div>{safe_text}</div></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="chat-row bot-row"><div class="bubble bot-bubble">'
            f'<div class="sender-label">⚪ Wei AI</div>{safe_text}</div></div>',
            unsafe_allow_html=True,
        )
        with st.form("chat_form", clear_on_submit=True):
    col_inp, col_btn = st.columns([6, 1])
    with col_inp:
        prompt = st.text_input("Сообщение", placeholder="Введите запрос...", label_visibility="collapsed")
    with col_btn:
        submitted = st.form_submit_button("➤", use_container_width=True)

if submitted and prompt:
    ask_wei(prompt)

with st.expander("📎 Прикрепить файл (.txt, .pdf, .docx) или запустить тест по документу", expanded=bool(st.session_state.doc_text)):
    uploaded = st.file_uploader("Выберите документ", type=["txt", "pdf", "docx"], label_visibility="collapsed")
    if uploaded is not None and uploaded.name != st.session_state.doc_name:
        extracted = extract_text_from_file(uploaded).strip()
        if extracted:
            st.session_state.doc_text = extracted[:12000]
            st.session_state.doc_name = uploaded.name
            st.success(f"Документ «{uploaded.name}» готов к работе ({len(st.session_state.doc_text)} симв.)")
        else:
            st.warning("Не удалось извлечь текст из файла.")

    if st.session_state.doc_text:
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("📝 Краткий конспект"):
                ask_wei("Сделай понятный структурированный конспект и выдели главные тезисы из документа.")
        with c2:
            if st.button("🎯 Тест по файлу"):
                ask_wei("Начни тест из 5 вопросов по загруженному документу. Задай первый вопрос!", custom_system=QUIZ_PROMPT)
        with c3:
            if st.button("❌ Удалить файл"):
                st.session_state.doc_text = ""
                st.session_state.doc_name = ""
                st.rerun()

