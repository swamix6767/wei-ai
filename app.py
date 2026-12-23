import time
import streamlit as st
import streamlit.components.v1 as components
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

st.set_page_config(
    page_title="WEI AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

SYSTEM_PROMPT = (
    "Ты — WEI AI. Отвечай кратко, по делу и на русском языке. "
    "Если вопрос неясен — уточни и всё равно дай полезный ответ."
)

if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown(
    """
    <style>
    :root { --bg:#17191D; --panel:#25282E; --border:#353941; --accent:#B9BEC8; --text:#E7E9ED; }
    .stApp { background: radial-gradient(circle at 50% -15%, #262c38 0%, var(--bg) 58%); color: var(--text); }
    header[data-testid="stHeader"], #MainMenu, footer { visibility: hidden; }
    div[data-testid="stChatMessage"] {
        background: var(--panel); border: 1px solid var(--border); border-radius: 16px;
        animation: weiFade 0.35s cubic-bezier(0.22, 1, 0.36, 1);
    }
    @keyframes weiFade { from { opacity:0; transform:translateY(8px); } to { opacity:1; transform:translateY(0); } }
    div[data-testid="stChatInput"] { background: var(--panel); border: 1px solid #454A53; border-radius: 18px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Плавный визуальный слой в духе образца (внутри iframe Streamlit)
components.html(
    """
    <div id="preloader" style="position:fixed;inset:0;background:#17191D;display:flex;align-items:center;justify-content:center;z-index:99;transition:opacity .7s ease,visibility .7s ease;">
      <div style="color:#E7E9ED;letter-spacing:.35em;font:700 13px/1 Inter,sans-serif;">WEI AI — LOADING</div>
    </div>
    <div style="border:1px solid #353941;border-radius:20px;padding:34px 24px;text-align:center;background:linear-gradient(180deg,#1d2027 0%,#17191D 100%);font-family:Inter,system-ui,sans-serif;color:#E7E9ED;overflow:hidden;">
      <div style="font-size:11px;letter-spacing:.28em;color:#B9BEC8;text-transform:uppercase;">Behind the interface</div>
      <div id="heroTitle" style="font-size:clamp(34px,7vw,78px);font-weight:800;letter-spacing:-.04em;line-height:.95;margin:12px 0;transition:transform .9s cubic-bezier(.22,1,.36,1),opacity .9s ease;opacity:0;transform:translateY(22px);">WEI AI</div>
      <div style="color:#B9BEC8;font-size:14px;max-width:520px;margin:0 auto;">Тёмный шоурум + чат ниже. Для максимальной инерции скролла как на видео вынеси index.html на GitHub Pages.</div>
    </div>
    <script>
      window.addEventListener('load', () => {
        setTimeout(() => {
          const p = document.getElementById('preloader');
          const t = document.getElementById('heroTitle');
          if (p) { p.style.opacity = '0'; p.style.visibility = 'hidden'; }
          if (t) { t.style.opacity = '1'; t.style.transform = 'translateY(0)'; }
        }, 350);
      });
    </script>
    """,
    height=230,
)

col_l, col_r = st.columns([6, 1])
with col_l:
    st.markdown("### ✦ Чат с WEI AI")
with col_r:
    if st.button("Очистить", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

def fallback_reply(text: str) -> str:
    return (
        f"GigaChat сейчас недоступен (проверь `CREDENTIALS` в Secrets), "
        f"но я вижу запрос: «{text}». Опиши задачу подробнее — помогу текстом или кодом."
    )

def stream_words(text: str):
    for w in text.split(" "):
        yield w + " "
        time.sleep(0.02)

prompt = st.chat_input("Задай любой вопрос...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        answer = ""
        try:
            credentials = st.secrets.get("CREDENTIALS")
            scope = st.secrets.get("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
            if not credentials:
                raise RuntimeError("Нет CREDENTIALS в Secrets")

            msgs = [Messages(role=MessagesRole.SYSTEM, content=SYSTEM_PROMPT)]
            for m in st.session_state.messages[-12:]:
                role = MessagesRole.USER if m["role"] == "user" else MessagesRole.ASSISTANT
                msgs.append(Messages(role=role, content=m["content"]))

            with GigaChat(credentials=credentials, scope=scope, verify_ssl_certs=False) as giga:
                res = giga.chat(Chat(messages=msgs, temperature=0.5))
                answer = res.choices[0].message.content or fallback_reply(prompt)
        except Exception as err:
            answer = fallback_reply(prompt)
            st.caption(f"Диагностика: {err}")

        saved = st.write_stream(stream_words(answer))
        st.session_state.messages.append({"role": "assistant", "content": saved})
