import asyncio, html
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
section[data-testid="stSidebar"] { background-color: #25282E !important; border-right: 1px solid #454A53; width: 260px !important; }
.block-container { max-width: 720px !important; padding-top: 3rem !important; }
.sb-head { display: flex; justify-content: space-between; font-size: 1.15rem; font-weight: 700; color: #E7E9ED; margin-bottom: 12px; }
section[data-testid="stSidebar"] .stTextInput input { background: #17191D !important; border: 1px solid #454A53 !important; border-radius: 10px !important; color: #E7E9ED !important; }
section[data-testid="stSidebar"] .stButton > button { background: transparent !important; border: none !important; color: #E7E9ED !important; text-align: left !important; justify-content: flex-start !important; padding: 6px 8px !important; border-radius: 8px !important; }
section[data-testid="stSidebar"] .stButton > button:hover { background: #454A53 !important; }
.sb-sec { font-size: 0.7rem; font-weight: 600; color: #B9BEC8; letter-spacing: 0.08em; margin: 12px 0 6px 6px; }
.sb-item { font-size: 0.85rem; color: #E7E9ED; padding: 6px 8px; border-radius: 8px; background: rgba(69, 74, 83, 0.35); margin-bottom: 10px; }
.logo-sq { width: 42px; height: 42px; margin: 0 auto 8px auto; background: #25282E; border: 1px solid #454A53; border-radius: 12px; display: flex; align-items: center; justify-content: center; color: #B9BEC8; font-size: 1.1rem; }
.brand-lbl { text-align: center; font-size: 0.7rem; letter-spacing: 0.14em; color: #B9BEC8; font-weight: 700; }
.hero-h1 { text-align: center; font-size: 2.2rem; font-weight: 700; color: #E7E9ED; margin-bottom: 6px; }
.hero-p { text-align: center; font-size: 0.9rem; color: #B9BEC8; max-width: 470px; margin: 0 auto 22px auto; }
div[data-testid="column"] .stButton > button { width: 100%; height: 60px; background: #25282E !important; border: 1px solid #454A53 !important; border-radius: 14px !important; color: #E7E9ED !important; text-align: left !important; padding: 8px 14px !important; font-size: 0.85rem !important; }
div[data-testid="column"] .stButton > button:hover { background: #454A53 !important; border-color: #B9BEC8 !important; }
.row { display: flex; margin-bottom: 12px; }
.u-row { justify-content: flex-end; }
.b-row { justify-content: flex-start; }
.bub { max-width: 80%; padding: 12px 16px; border-radius: 16px; line-height: 1.5; }
.u-bub { background: #454A53; color: #E7E9ED; border: 1px solid #B9BEC8; border-bottom-right-radius: 4px; }
.b-bub { background: #25282E; color: #E7E9ED; border: 1px solid #454A53; border-bottom-left-radius: 4px; }
.lbl { font-size: 0.72rem; font-weight: 600; margin-bottom: 4px; color: #B9BEC8; }
div[data-testid="stForm"] { background: #25282E; border: 1px solid #454A53; border-radius: 22px; padding: 12px 16px; margin-top: 24px; }
div[data-testid="stForm"] .stTextInput input { background: transparent !important; color: #E7E9ED !important; border: none !important; }
div[data-testid="stForm"] div[data-baseweb="select"] > div { background: #17191D !important; border: 1px solid #454A53 !important; border-radius: 10px !important; color: #E7E9ED !important; }
div[data-testid="stFormSubmitButton"] button { background: #454A53 !important; color: #E7E9ED !important; border-radius: 50% !important; width: 34px !important; height: 34px !important; padding: 0 !important; border: 1px solid #B9BEC8 !important; float: right; }
div[data-testid="stFormSubmitButton"] button:hover { background: #B9BEC8 !important; color: #17191D !important; }
div[data-testid="stExpander"] { background: #25282E !important; border: 1px solid #454A53 !important; border-radius: 14px !important; margin-top: 10px; }
.foot-note { text-align: center; font-size: 0.7rem; color: #B9BEC8; opacity: 0.7; margin-top: 8px; }
</style>""", unsafe_allow_html=True)

for k, v in [("messages", []), ("doc_text", ""), ("doc_name", "")]:
    if k not in st.session_state: st.session_state[k] = v

def read_doc(f) -> str:
    n = f.name.lower()
    if n.endswith(".txt"): return f.read().decode("utf-8", errors="ignore")
    if n.endswith(".pdf"): return "\n".join(p.extract_text() or "" for p in PdfReader(f).pages)
    if n.endswith(".docx"): return "\n".join(p.text for p in Document(f).paragraphs)
    return ""

QUIZ = "Ты — репетитор Wei. Задавай по 1 вопросу за раз с вариантами А, Б, В, Г. Разбери ответ и задай следующий. После 5 вопросов поставь оценку от 2 до 5."
PROMPTS = {"Без темы": "Ты — ассистент Wei AI. Отвечай понятно и по делу на русском языке.", "Учитель": "Ты — учитель Wei. Объясняй сложные темы простыми словами.", "Тренажёр / Тест": QUIZ, "Эксперт": "Ты — эксперт Wei. Отвечай точно и кратко."}

with st.sidebar:
    st.markdown('<div class="sb-head"><div><span style="color:#B9BEC8">✦</span> Wei AI</div><div>☼</div></div>', unsafe_allow_html=True)
    st.text_input("Поиск", placeholder="🔍 Поиск по истории", label_visibility="collapsed")
    for btn_lbl in ["○  Новый чат", "🖼  Объяснить код", "📄  Новый документ", "🎯  Новая викторина"]:
        if st.button(btn_lbl, use_container_width=True): st.session_state.messages = []; st.rerun()
    st.markdown('<div class="sb-sec">НЕДАВНИЕ</div>', unsafe_allow_html=True)
    c_lbl = st.session_state.messages[:22] + "..." if st.session_state.messages else "Новый чат"
    st.markdown(f'<div class="sb-item">✦ {html.escape(c_lbl)}</div>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("💳 **Лимит:** GigaChat-2 Free")
    if st.session_state.messages:
        txt = "\n".join(f"[{m['role']}]: {m['content']}" for m in st.session_state.messages)
        st.download_button("📥 Скачать чат (.txt)", txt.encode("utf-8"), f"wei_{datetime.now().strftime('%H%M')}.txt", use_container_width=True)

def ask_wei(text: str, sys_p: str = None, m_name: str = "GigaChat-2", r_name: str = "Без темы"):
    st.session_state.messages.append({"role": "user", "content": text})
    inst = (sys_p or PROMPTS[r_name]) + (f"\n\nДокумент ({st.session_state.doc_name}):\n{st.session_state.doc_text}" if st.session_state.doc_text else "")
    msgs = [Messages(role=MessagesRole.SYSTEM, content=inst)] + [Messages(role=(MessagesRole.USER if m["role"] == "user" else MessagesRole.ASSISTANT), content=m["content"]) for m in st.session_state.messages]
    with st.spinner("Wei печатает..."):
        try:
            asyncio.set_event_loop(asyncio.new_event_loop())
            with GigaChat(credentials=CREDENTIALS, model=m_name, verify_ssl_certs=False) as g:
                ans = next(iter(g.chat(Chat(messages=msgs)).choices)).message.content
        except Exception as e: ans = f"Ошибка: {e}"
    st.session_state.messages.append({"role": "assistant", "content": ans})
    st.rerun()

if not st.session_state.messages:
    st.markdown('<div class="logo-sq">✦</div><div class="brand-lbl">WEI AI</div><div class="hero-h1">Чем займёмся?</div><div class="hero-p">Сформулируйте задачу своими словами — помогу найти ответ, написать текст или придумать идею.</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("</> Написать\nкод  ↗"): ask_wei("Напиши простую игру 'Угадай число' на Python с комментариями.")
    with c2:
        if st.button("📄 Создать\nконспект  ↗"): ask_wei("Составь короткий план подготовки к экзамену за 2 недели.")
    with c3:
        if st.button("🎯 Пройти\nвикторину  ↗"): ask_wei("Начни тест по информатике из 5 вопросов. Задай первый!", sys_p=QUIZ)

for m in st.session_state.messages:
    s = html.escape(m["content"]).replace("\n", "<br>")
    cls = ("u-row", "u-bub", "Вы") if m["role"] == "user" else ("b-row", "b-bub", "✦ Wei AI")
    st.markdown(f'<div class="row {cls}"><div class="bub {cls}"><div class="lbl">{cls}</div>{s}</div></div>', unsafe_allow_html=True)

with st.form("chat", clear_on_submit=True):
    prompt = st.text_input("Сообщение", placeholder="Напишите сообщение...", label_visibility="collapsed")
    f1, f2, f3 = st.columns(3)
    with f1: sel_model = st.selectbox("Модель", ["GigaChat-2", "GigaChat-2-Pro", "GigaChat-2-Max"], label_visibility="collapsed")
    with f2: sel_role = st.selectbox("Тема", list(PROMPTS.keys()), label_visibility="collapsed")
    with f3: submitted = st.form_submit_button("↑")

if submitted and prompt: ask_wei(prompt, m_name=sel_model, r_name=sel_role)

with st.expander("📎 Прикрепить документ (.txt, .pdf, .docx)", expanded=bool(st.session_state.doc_text)):
    up = st.file_uploader("Файл", type=["txt", "pdf", "docx"], label_visibility="collapsed")
    if up and up.name != st.session_state.doc_name:
        t = read_doc(up).strip()
        if t: st.session_state.doc_text, st.session_state.doc_name = t[:12000], up.name; st.success(f"Загружен: {up.name}")
    if st.session_state.doc_text:
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("📝 Краткий конспект"): ask_wei("Сделай краткий конспект из загруженного документа.")
        with b2:
            if st.button("🎯 Тест по файлу"): ask_wei("Начни тест из 5 вопросов по документу. Задай первый!", sys_p=QUIZ)
        with b3:
            if st.button("❌ Убрать"): st.session_state.doc_text, st.session_state.doc_name = "", ""; st.rerun()

st.markdown('<div class="foot-note">Искусственный интеллект может ошибаться. Перепроверяйте ответы.</div>', unsafe_allow_html=True)
