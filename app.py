import asyncio
import html
from datetime import datetime
import streamlit as st
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole
from pypdf import PdfReader
from docx import Document

st.set_page_config(page_title="Wei AI", page_icon="⚪", layout="wide", initial_sidebar_state="collapsed")
CREDENTIALS = st.secrets["CREDENTIALS"]

st.markdown("""<style>
.stApp { background: radial-gradient(circle at 50% 22%, #2C3038 0%, #1C1F24 48%, #17191D 100%); color: #E7E9ED; }
header[data-testid="stHeader"] { background: transparent !important; }
section[data-testid="stSidebar"] { background: rgba(37, 40, 46, 0.72) !important; backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px); border-right: 1px solid rgba(185, 190, 200, 0.16); border-radius: 0 28px 28px 0; }
.block-container { max-width: 820px !important; padding-top: 2rem !important; }
.orb { width: 68px; height: 68px; margin: 0 auto 1rem auto; border-radius: 50%; background: radial-gradient(circle at 30% 28%, #E7E9ED, #B9BEC8 35%, #454A53 75%, #17191D); box-shadow: 0 0 32px rgba(185, 190, 200, 0.28), inset 0 0 12px rgba(231, 233, 237, 0.4); border: 1px solid rgba(231, 233, 237, 0.35); }
.title { text-align: center; font-size: 2.2rem; font-weight: 700; color: #E7E9ED; }
.sub { text-align: center; color: #B9BEC8; margin-bottom: 2rem; }
div[data-testid="column"] .stButton > button { width: 100%; height: 108px; background: rgba(37, 40, 46, 0.48) !important; backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); border: 1px solid rgba(185, 190, 200, 0.18) !important; border-radius: 24px !important; color: #E7E9ED !important; text-align: left !important; padding: 16px 18px !important; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25); transition: all 0.2s ease !important; }
div[data-testid="column"] .stButton > button:hover { background: rgba(69, 74, 83, 0.55) !important; border-color: rgba(185, 190, 200, 0.45) !important; transform: translateY(-2px); }
.row { display: flex; margin-bottom: 12px; }
.u-row { justify-content: flex-end; }
.b-row { justify-content: flex-start; }
.bub { max-width: 80%; padding: 14px 18px; border-radius: 22px; line-height: 1.5; backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); }
.u-bub { background: rgba(69, 74, 83, 0.65); color: #E7E9ED; border: 1px solid rgba(185, 190, 200, 0.32); border-bottom-right-radius: 6px; }
.b-bub { background: rgba(37, 40, 46, 0.52); color: #E7E9ED; border: 1px solid rgba(185, 190, 200, 0.16); border-bottom-left-radius: 6px; }
.lbl { font-size: 0.72rem; font-weight: 600; margin-bottom: 4px; color: #B9BEC8; }
div[data-testid="stForm"] { background: rgba(37, 40, 46, 0.55); backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); border: 1px solid rgba(185, 190, 200, 0.22); border-radius: 26px; padding: 14px 16px; margin-top: 1rem; box-shadow: 0 8px 30px rgba(0, 0, 0, 0.3); }
.stTextInput input { background: transparent !important; color: #E7E9ED !important; }
div[data-testid="stFormSubmitButton"] button { background: rgba(185, 190, 200, 0.9) !important; color: #17191D !important; border-radius: 18px !important; font-weight: 700 !important; padding: 0.4rem 1.3rem !important; }
div[data-testid="stFormSubmitButton"] button:hover { background: #E7E9ED !important; }
div[data-testid="stExpander"] { background: rgba(37, 40, 46, 0.45) !important; backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); border: 1px solid rgba(185, 190, 200, 0.18) !important; border-radius: 24px !important; margin-top: 0.8rem; overflow: hidden; }
</style>""", unsafe_allow_html=True)

for k, v in [("messages", []), ("doc_text", ""), ("doc_name", "")]:
    if k not in st.session_state:
        st.session_state[k] = v

def read_doc(f) -> str:
    n = f.name.lower()
    if n.endswith(".txt"):
        return f.read().decode("utf-8", errors="ignore")
    if n.endswith(".pdf"):
        return "\n".join(p.extract_text() or "" for p in PdfReader(f).pages)
    if n.endswith(".docx"):
        return "\n".join(p.text for p in Document(f).paragraphs)
    return ""

QUIZ = "Ты — репетитор Wei. Задавай строго по 1 вопросу за раз с вариантами А, Б, В, Г. Разбери ответ и задай следующий. После 5 вопросов поставь оценку от 2 до 5."
PROMPTS = {
    "Помощник": "Ты — ассистент Wei AI. Отвечай понятно и по делу на русском языке.",
    "Учитель": "Ты — учитель Wei. Объясняй сложные темы простыми словами.",
    "Тренажёр / Тест": QUIZ,
    "Эксперт": "Ты — эксперт Wei. Отвечай точно и кратко.",
}

with st.sidebar:
    st.markdown("### ⚪ Wei AI")
    if st.button("➕ Новый чат", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    model = st.selectbox("Модель:", ["GigaChat-2", "GigaChat-2-Pro", "GigaChat-2-Max"])
    role = st.selectbox("Режим:", list(PROMPTS.keys()))
    if st.session_state.messages:
        txt = "\n".join(f"[{m['role']}]: {m['content']}" for m in st.session_state.messages)
        st.download_button("📥 Скачать чат", txt.encode("utf-8"), f"wei_{datetime.now().strftime('%H%M')}.txt", use_container_width=True)

def ask_wei(text: str, sys_p: str = None):
    st.session_state.messages.append({"role": "user", "content": text})
    inst = sys_p or PROMPTS[role]
    if st.session_state.doc_text:
        inst += f"\n\nДокумент ({st.session_state.doc_name}):\n{st.session_state.doc_text}"
    msgs = [Messages(role=MessagesRole.SYSTEM, content=inst)]
    for m in st.session_state.messages:
        r = MessagesRole.USER if m["role"] == "user" else MessagesRole.ASSISTANT
        msgs.append(Messages(role=r, content=m["content"]))
    with st.spinner("Wei думает..."):
        try:
            asyncio.set_event_loop(asyncio.new_event_loop())
            with GigaChat(credentials=CREDENTIALS, model=model, verify_ssl_certs=False) as g:
                ans = next(iter(g.chat(Chat(messages=msgs)).choices)).message.content
        except Exception as e:
            ans = f"Ошибка: {e}"
    st.session_state.messages.append({"role": "assistant", "content": ans})
    st.rerun()

if not st.session_state.messages:
    st.markdown('<div class="orb"></div><div class="title">Добро пожаловать в Wei AI</div><div class="sub">Интеллектуальный ассистент для учёбы, анализа документов и тестов</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("</> Объясни код\n\nИгра 'Угадай число' на Python"):
            ask_wei("Напиши простую игру 'Угадай число' на Python с комментариями.")
    with c2:
        if st.button("🎯 Викторина\n\nТест по информатике (5 вопросов)"):
            ask_wei("Начни тест по информатике из 5 вопросов. Задай первый!", sys_p=QUIZ)
    with c3:
        if st.button("✨ План учёбы\n\nПодготовка к экзамену за 2 недели"):
            ask_wei("Составь короткий план подготовки к экзамену за 2 недели.")

for m in st.session_state.messages:
    s = html.escape(m["content"]).replace("\n", "<br>")
    cls = ("u-row", "u-bub", "Вы") if m["role"] == "user" else ("b-row", "b-bub", "⚪ Wei AI")
    st.markdown(f'<div class="row {cls}"><div class="bub {cls}"><div class="lbl">{cls}</div>{s}</div></div>', unsafe_allow_html=True)

with st.form("chat", clear_on_submit=True):
    prompt = st.text_input("Запрос", placeholder="Напишите сообщение...", label_visibility="collapsed")
    if st.form_submit_button("Отправить") and prompt:
        ask_wei(prompt)

with st.expander("📎 Файл (.txt, .pdf, .docx) и тест по документу", expanded=bool(st.session_state.doc_text)):
    up = st.file_uploader("Файл", type=["txt", "pdf", "docx"], label_visibility="collapsed")
    if up and up.name != st.session_state.doc_name:
        t = read_doc(up).strip()
        if t:
            st.session_state.doc_text, st.session_state.doc_name = t[:12000], up.name
            st.success(f"Загружен: {up.name}")
    if st.session_state.doc_text:
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("📝 Конспект"):
                ask_wei("Сделай краткий конспект из загруженного документа.")
        with b2:
            if st.button("🎯 Тест по файлу"):
                ask_wei("Начни тест из 5 вопросов по документу. Задай первый!", sys_p=QUIZ)
        with b3:
            if st.button("❌ Удалить"):
                st.session_state.doc_text, st.session_state.doc_name = "", ""
                st.rerun()
