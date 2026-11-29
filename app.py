import asyncio
import streamlit as st
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

st.set_page_config(page_title="Wei AI", page_icon="🤖")
st.title("Wei AI 🤖")

CREDENTIALS = st.secrets["CREDENTIALS"]


with st.sidebar:
    st.header("Настройки Wei")
    model = st.selectbox(
        "Модель GigaChat:",
        ["GigaChat-2", "GigaChat-2-Pro", "GigaChat-2-Max"],
    )
    role_mode = st.selectbox(
        "Режим общения:",
        [
            "Дружелюбный помощник",
            "Учитель информатики (объясняет просто)",
            "Строгий эксперт (кратко и по делу)",
        ],
    )
    if st.button("Очистить диалог"):
        st.session_state.messages = []
        st.experimental_rerun()

system_prompts = {
    "Дружелюбный помощник": "Ты — полезный и дружелюбный ИИ-помощник по имени Wei. Отвечай на русском языке.",
    "Учитель информатики (объясняет просто)": "Ты — терпеливый учитель информатики по имени Wei. Объясняй сложные темы простыми словами с примерами.",
    "Строгий эксперт (кратко и по делу)": "Ты — эксперт по имени Wei. Отвечай максимально точно, структурированно и без лишней воды.",
}

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    if message["role"] == "user":
        st.markdown(f"**Ты:** {message['content']}")
    elif message["role"] == "assistant":
        st.info(f"**Wei:** {message['content']}")

with st.form("chat_form", clear_on_submit=True):
    prompt = st.text_input("Напиши вопрос для Wei...")
    submitted = st.form_submit_button("Отправить")

if submitted and prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    giga_messages = [
        Messages(role=MessagesRole.SYSTEM, content=system_prompts[role_mode])
    ]
    for m in st.session_state.messages:
        role = MessagesRole.USER if m["role"] == "user" else MessagesRole.ASSISTANT
        giga_messages.append(Messages(role=role, content=m["content"]))

    with st.spinner("Wei думает..."):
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
            answer = f"Ошибка: {e}"

    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.experimental_rerun()
