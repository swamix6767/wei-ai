import asyncio
import html
from datetime import datetime
import streamlit as st
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole
from pypdf import PdfReader
from docx import Document

st.set_page_config(page_title="Wei AI", page_icon="✦", layout="wide", initial_sidebar_state="expanded")
CREDENTIALS = st.secrets["CREDENTIALS"]

st.markdown("""<style>
.stApp { background-color: #17191D; color: #E7E9ED; }
header[data-testid="stHeader"] { background: transparent !important; }
section[data-testid="stSidebar"] { background-color: #1D2025 !important; border-right: 1px solid #2A2E37; width: 250px !important; }
.block-container { max-width: 740px !important; padding-top: 3.5rem !important; padding-bottom: 1.5rem !important; }
.logo-box { width: 40px; height: 40px; margin: 0 auto 10px auto; background: #25282E; border: 1px solid #3C414B; border-radius: 12px; display: flex; align-items: center; justify-content: center; color: #B9BEC8; font-size: 1.1rem; }
.brand-tag { text-align: center; font-size: 0.7rem; letter-spacing: 0.14em; color: #B9BEC8; font-weight: 600; margin-bottom: 4px; }
.hero-title { text-align: center; font-size: 2.2rem; font-weight: 700; color: #E7E9ED; margin-bottom: 6px; }
.hero-sub { text-align: center; font-size: 0.9rem; color: #9CA3AF; max-width: 490px; margin: 0 auto 24px auto; line-height: 1.4; }
div[data-testid="column"] .stButton > button { width: 100%; height: 60px; background: #25282E !important; border: 1px solid #353942 !important; border-radius: 14px !important; color: #E7E9ED !important; text-align: left !important; padding: 8px 14px !important; font-size: 0.85rem !important; line-height: 1.25 !important; }
div[data-testid="column"] .stButton > button:hover { background: #2D313A !important; border-color: #B9BEC8 !important; }
section[data-testid="stSidebar"] .stButton > button { background: transparent !important; border: none !important; color: #E7E9ED !important; text-align: left !important; justify-content: flex-start !important; padding: 6px 8px !important; border-radius: 10px !important; font-size: 0.9rem !important; }
section[data-testid="stSidebar"] .stButton > button:hover { background: #25282E !important; }
.row { display: flex; margin-bottom: 12px; }
.u-row { justify-content: flex-end; }
.b-row { justify-content: flex-start; }
.bub { max-width: 80%; padding: 12px 16px; border-radius: 16px; line-height: 1.5; font-size: 0.95rem; }
.u-bub { background: #454A53; color: #E7E9ED; border: 1px solid rgba(185,190,200,0.25); border-bottom-right-radius: 4px; }
.b-bub { background: #25282E; color: #E7E9ED; border: 1px solid #353942; border-bottom-left-radius: 4px; }
.lbl { font-size: 0.72rem; font-weight: 600; margin-bottom: 4px; color: #B9BEC8; }
div[data-testid="stForm"] { background: #25282E; border: 1px solid #383D47; border-radius: 22px; padding: 12px 16px; margin-top: 28px; }
.stTextInput input { background: transparent !important; color: #E7E9ED !important; font-size: 0.96rem !important; }
div[data-testid="stFormSubmitButton"] button { background: #383D47 !important; color: #E7E9ED !important; border-radius: 50% !important; width: 34px !important; height: 34px !important; padding: 0 !important; font-weight: 700 !important; border: 1px solid #454A53 !important; }
div[data-testid="stFormSubmitButton"] button:hover { background: #B9BEC8 !important; color: #17191D !important; }
div[data-testid="stExpander"] { background: #25282E !important; border: 1px solid #353942 !important; border-radius: 16px !important; margin-top: 10px; }
.foot-note { text-align: center; font-size: 0.7rem; color: #6B7280; margin-top: 8px; }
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
    "Без темы": "Ты — интеллектуальный ассистент Wei AI. Отвечай понятно, красиво и по делу на русском языке.",
    "Учитель": "Ты — школьный учитель Wei. Объясняй сложные темы простыми словами с примерами.",
    "Тренажёр / Тест": QUIZ,
    "Эксперт": "Ты — эксперт Wei. Отвечай максимально точно, структурированно и кратко.",
}

with st.sidebar:
    st.markdown("### ✦ **Wei AI**")
    if st.button("○  Новый чат", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    if st.button("📄  Новый документ", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    if st.button("🎯  Новая викторина", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.markdown("---")
    st.caption("НЕДАВНИЕ")
    t_chat = st.session_state.messages[:22] + "..." if st.session_state.messages else "Новый чат"
    st.markdown(f"✦ {html.escape(t_chat)}")
    st.markdown("---")
    if st.session_state.messages:
        txt = "\n".join(f"[{m['role']}]: {m['content']}" for m in st.session_state.messages)
        st.download_button("📥 Скачать чат (.txt)", txt.encode("utf-8"), f"wei_{datetime.now().strftime('%H%M')}.txt", use_container_width=True)
    st.caption("Wei AI • Graphite Edition")

def ask_wei(text: str, sys_p: str = None, m_name: str = "GigaChat-2", r_name: str = "Без темы"):
    st.session_state.messages.append({"role": "user", "content": text})
    inst = sys_p or PROMPTS[r_name]
    if st.session_state.doc_text:
        inst += f"\n\nДокумент ({st.session_state.doc_name}):\n{st.session_state.doc_text}"
    msgs = [Messages(role=MessagesRole.SYSTEM, content=inst)]
    for m in st.session_state.messages:
        r = MessagesRole.USER if m["role"] == "user" else MessagesRole.ASSISTANT
        msgs.append(Messages(role=r, content=m["content"]))
    with st.spinner("Wei печатает..."):
        try:
            asyncio.set_event_loop(asyncio.new_event_loop())
            with GigaChat(credentials=CREDENTIALS, model=m_name, verify_ssl_certs=False) as g:
                ans = next(iter(g.chat(Chat(messages=msgs)).choices)).message.content
        except Exception as e:
            ans = f"Ошибка: {e}"
    st.session_state.messages.append({"role": "assistant", "content": ans})
    st.rerun()

if not st.session_state.messages:
    st.markdown("""
    <div class="logo-box">✦</div>
    <div class="brand-tag">WEI AI</div>
    <div class="hero-title">Чем займёмся?</div>
    <div class="hero-sub">Сформулируйте задачу своими словами — помогу найти ответ, написать текст или придумать идею.</div>
    """, unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("</> Написать\nкод  ↗"):
            ask_wei("Напиши простую игру 'Угадай число' на Python с комментариями.")
    with c2:
        if st.button("📄 Создать\nконспект  ↗"):
            ask_wei("Составь короткий и понятный план подготовки к экзамену за 2 недели.")
    with c3:
        if st.button("🎯 Пройти\nвикторину  ↗"):
            ask_wei("Начни тест по информатике из 5 вопросов. Задай первый!", sys_p=QUIZ)

for m in st.session_state.messages:
    s = html.escape(m["content"]).replace("\n", "<br>")
    cls = ("u-row", "u-bub", "Вы") if m["role"] == "user" else ("b-row", "b-bub", "✦ Wei AI")
    st.markdown(f'<div class="row {cls}"><div class="bub {cls}"><div class="lbl">{cls}</div>{s}</div></div>', unsafe_allow_html=True)

with st.form("chat", clear_on_submit=True):
    prompt = st.text_input("Сообщение", placeholder="Напишите сообщение...", label_visibility="collapsed")
    f1, f2, f3 = st.columns(3)
    with f1:
        sel_model = st.selectbox("Модель", ["GigaChat-2", "GigaChat-2-Pro", "GigaChat-2-Max"], label_visibility="collapsed")
    with f2:
        sel_role = st.selectbox("Тема", list(PROMPTS.keys()), label_visibility="collapsed")
    with f3:
        submitted = st.form_submit_button("↑")

if submitted and prompt:
    ask_wei(prompt, m_name=sel_model, r_name=sel_role)

with st.expander("📎 Прикрепить файл (.txt, .pdf, .docx)", expanded=bool(st.session_state.doc_text)):
    up = st.file_uploader("Файл", type=["txt", "pdf", "docx"], label_visibility="collapsed")
    if up and up.name != st.session_state.doc_name:
        t = read_doc(up).strip()
        if t:
            st.session_state.doc_text, st.session_state.doc_name = t[:12000], up.name
            st.success(f"Загружен: {up.name}")
    if st.session_state.doc_text:
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("📝 Краткий конспект"):
                ask_wei("Сделай краткий конспект из загруженного документа.")
        with b2:
            if st.button("🎯 Тест по файлу"):
                ask_wei("Начни тест из 5 вопросов по документу. Задай первый!", sys_p=QUIZ)
        with b3:
            if st.button("❌ Убрать"):
                st.session_state.doc_text, st.session_state.doc_name = "", ""
                st.rerun()

st.markdown('<div class="foot-note">Искусственный интеллект может ошибаться. Перепроверяйте ответы.</div>', unsafe_allow_html=True)
