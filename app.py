import asyncio
import html
from datetime import datetime
import streamlit as st
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

st.set_page_config(page_title="Wei AI — Умный ассистент", page_icon="🤖", layout="centered", initial_sidebar_state="collapsed")

CREDENTIALS = st.secrets["CREDENTIALS"]

# Красивые стили (CSS) для современного интерфейса
st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
        padding: 1.5rem;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 15px rgba(79, 70, 229, 0.25);
    }
    .main-header h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
    }
    .main-header p {
        margin: 0.4rem 0 0 0;
        opacity: 0.9;
        font-size: 0.95rem;
    }
    .chat-row {
        display: flex;
        margin-bottom: 12px;
    }
    .user-row {
        justify-content: flex-end;
    }
    .bot-row {
        justify-content: flex-start;
    }
    .bubble {
        max-width: 82%;
        padding: 12px 16px;
        border-radius: 16px;
        font-size: 0.96rem;
        line-height: 1.5;
        word-wrap: break-word;
    }
    .user-bubble {
        background: linear-gradient(135deg, #4F46E5 0%, #6366F1 100%);
        color: white;
        border-bottom-right-radius: 4px;
        box-shadow: 0 2px 8px rgba(79, 70, 229, 0.2);
    }
    .bot-bubble {
        background-color: #F3F4F6;
        color: #1F2937;
        border: 1px solid #E5E7EB;
        border-bottom-left-radius: 4px;
    }
    .sender-label {
        font-size: 0.75rem;
        font-weight: 600;
        margin-bottom: 4px;
        opacity: 0.75;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Шапка приложения
st.markdown(
    """
    <div class="main-header">
        <h1>🤖 Wei AI</h1>
        <p>Персональный интеллектуальный ассистент на базе GigaChat-2</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []

system_prompts = {
    "Дружелюбный помощник": "Ты — полезный и дружелюбный ИИ-помощник по имени Wei. Отвечай понятно и красиво на русском языке.",
    "Учитель (объясняет просто)": "Ты — терпеливый школьный учитель по имени Wei. Объясняй сложные темы простыми словами с наглядными примерами.",
    "Строгий эксперт": "Ты — эксперт по имени Wei. Отвечай максимально точно, структурированно и кратко.",
    "Помощник программиста": "Ты — опытный разработчик на Python по имени Wei. Пиши чистый код с понятными комментариями.",
}

# Боковая панель управления
with st.sidebar:
    st.markdown("### ⚙️ Панель управления")
    model = st.selectbox(
        "Нейросеть:",
        ["GigaChat-2", "GigaChat-2-Pro", "GigaChat-2-Max"],
    )
    role_mode = st.selectbox(
        "Режим ассистента:",
        list(system_prompts.keys()),
    )

    st.markdown("---")
    st.markdown(f"💬 **Сообщений в диалоге:** {len(st.session_state.messages)}")

    # Кнопка скачивания истории чата
    if st.session_state.messages:
        chat_lines = []
        for m in st.session_state.messages:
            who = "Пользователь" if m["role"] == "user" else "Wei AI"
            chat_lines.append(f"[{who}]:\n{m['content']}\n")
        chat_text = "\n".join(chat_lines)

        st.download_button(
            label="📥 Скачать диалог (.txt)",
            data=chat_text.encode("utf-8"),
            file_name=f"wei_chat_{datetime.now().strftime('%H%M')}.txt",
            mime="text/plain",
        )

    if st.button("🗑️ Очистить диалог"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.caption("Индивидуальный проект • Python + Streamlit + GigaChat API")


def ask_wei(user_text: str):
    st.session_state.messages.append({"role": "user", "content": user_text})

    giga_messages = [
        Messages(role=MessagesRole.SYSTEM, content=system_prompts[role_mode])
    ]
    for m in st.session_state.messages:
        role = MessagesRole.USER if m["role"] == "user" else MessagesRole.ASSISTANT
        giga_messages.append(Messages(role=role, content=m["content"]))

    with st.spinner("Wei печатает ответ..."):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            with GigaChat(
                credentials=CREDENTIALS,
                model=model,
                verify_ssl_certs=False,
            ) as giga:
                response = giga.chat(Chat(messages=giga_messages))
                first_choice = next(iter(response.choices))
                answer = first_choice.message.content
        except Exception as e:
            answer = f"Произошла ошибка: {e}"

    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()


# Приветственный экран с быстрыми подсказками
if not st.session_state.messages:
    st.markdown("#### 👋 Чем я могу помочь сегодня? Выбери пример или задай свой вопрос:")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🧠 Объясни ИИ простыми словами"):
            ask_wei("Объясни простыми словами, как работают нейросети, в 4-5 предложениях.")
    with col2:
        if st.button("📚 План подготовки к экзамену"):
            ask_wei("Составь короткий и эффективный план подготовки к экзамену за 2 недели.")
    with col3:
        if st.button("💻 Пример кода на Python"):
            ask_wei("Напиши простую игру 'Угадай число' на Python с комментариями.")

# Отрисовка пузырей сообщений
for message in st.session_state.messages:
    safe_text = html.escape(message["content"]).replace("\n", "<br>")
    if message["role"] == "user":
        st.markdown(
            f"""
            <div class="chat-row user-row">
                <div class="bubble user-bubble">
                    <div class="sender-label">Вы</div>
                    {safe_text}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="chat-row bot-row">
                <div class="bubble bot-bubble">
                    <div class="sender-label">🤖 Wei AI</div>
                    {safe_text}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# Поле ввода сообщения
with st.form("chat_form", clear_on_submit=True):
    prompt = st.text_input("Введите ваше сообщение...")
    submitted = st.form_submit_button("Отправить ➤")

if submitted and prompt:
    ask_wei(prompt)
