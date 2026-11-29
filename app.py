import asyncio
import html
from datetime import datetime
import streamlit as st
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole
from pypdf import PdfReader
from docx import Document

st.set_page_config(
    page_title="Wei AI — Умный ассистент",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

CREDENTIALS = st.secrets["CREDENTIALS"]

st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
        padding: 1.5rem;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin-bottom: 1.2rem;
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

st.markdown(
    """
    <div class="main-header">
        <h1>🤖 Wei AI</h1>
        <p>Персональный ИИ-репетитор: анализ документов и интерактивные тесты</p>
    </div>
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


system_prompts = {
    "Дружелюбный помощник": "Ты — полезный и дружелюбный ИИ-помощник по имени Wei. Отвечай понятно и красиво на русском языке.",
    "Учитель (объясняет просто)": "Ты — терпеливый школьный учитель по имени Wei. Объясняй сложные темы простыми словами с наглядными примерами.",
    "Тренажёр / Викторина": (
        "Ты — интерактивный репетитор-экзаменатор по имени Wei. Проводи тест по теме пользователя или загруженному документу. "
        "Правила: задавай СТРОГО ПО ОДНОМУ вопросу за раз (с вариантами ответа А, Б, В, Г или открытым вопросом) и жди ответа ученика. "
        "Когда ученик ответит, кратко разбери его ответ (верно или нет и почему) и задай следующий вопрос. "
        "После 5 вопросов подведи итог и поставь школьную оценку от 2 до 5."
    ),
    "Строгий эксперт": "Ты — эксперт по имени Wei. Отвечай максимально точно, структурированно и кратко.",
}

# Боковая панель управления
with st.sidebar:
    st.markdown("### ⚙️ Настройки Wei AI")
    model = st.selectbox(
        "Нейросеть:",
        ["GigaChat-2", "GigaChat-2-Pro", "GigaChat-2-Max"],
    )
    role_mode = st.selectbox(
        "Режим работы:",
        list(system_prompts.keys()),
    )

    st.markdown("---")
    st.markdown(f"💬 **Сообщений:** {len(st.session_state.messages)}")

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
        )

    if st.button("🗑️ Очистить диалог"):
        st.session_state.messages = []
        st.rerun()

# Блок загрузки конспекта или документа
with st.expander("📎 Загрузить конспект или учебник (.txt, .pdf, .docx)", expanded=bool(st.session_state.doc_text)):
    uploaded = st.file_uploader("Выберите файл для анализа или теста", type=["txt", "pdf", "docx"])
    if uploaded is not None and uploaded.name != st.session_state.doc_name:
        extracted = extract_text_from_file(uploaded).strip()
        if extracted:
            st.session_state.doc_text = extracted[:12000]
            st.session_state.doc_name = uploaded.name
            st.success(f"Документ «{uploaded.name}» загружен ({len(st.session_state.doc_text)} симв.)")
        else:
            st.warning("Не удалось извлечь текст из файла. Попробуйте другой документ.")

    if st.session_state.doc_text:
        col_d1, col_d2, col_d3 = st.columns(3)
        with col_d1:
            summary_clicked = st.button("📝 Краткий пересказ")
        with col_d2:
            quiz_doc_clicked = st.button("🎯 Тест по документу")
        with col_d3:
            if st.button("❌ Убрать файл"):
                st.session_state.doc_text = ""
                st.session_state.doc_name = ""
                st.rerun()
    else:
        summary_clicked = False
        quiz_doc_clicked = False


def ask_wei(user_text: str, custom_system: str = None):
    st.session_state.messages.append({"role": "user", "content": user_text})

    base_instruction = custom_system if custom_system else system_prompts[role_mode]
    if st.session_state.doc_text:
        base_instruction += (
            f"\n\nУ пользователя загружен документ «{st.session_state.doc_name}». "
            f"Опирайся на его текст при ответе или составлении вопросов:\n---\n{st.session_state.doc_text}\n---"
        )

    giga_messages = [Messages(role=MessagesRole.SYSTEM, content=base_instruction)]
    for m in st.session_state.messages:
        role = MessagesRole.USER if m["role"] == "user" else MessagesRole.ASSISTANT
        giga_messages.append(Messages(role=role, content=m["content"]))

    with st.spinner("Wei анализирует и готовит ответ..."):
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


if summary_clicked:
    ask_wei("Сделай понятный структурированный конспект и выдели главные тезисы из загруженного документа.")

if quiz_doc_clicked:
    ask_wei(
        "Начни интерактивный тест из 5 вопросов по загруженному документу. Задай первый вопрос!",
        custom_system=system_prompts["Тренажёр / Викторина"],
    )

# Приветственный экран с быстрыми сценариями
if not st.session_state.messages:
    st.markdown("#### 👋 Выбери сценарий или загрузи свой конспект выше:")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🎯 Пройти тест по информатике"):
            ask_wei(
                "Проведи для меня интерактивную викторину по основам Python и алгоритмам из 5 вопросов. Задай первый вопрос!",
                custom_system=system_prompts["Тренажёр / Викторина"],
            )
    with col2:
        if st.button("🧠 Объясни тему простыми словами"):
            ask_wei("Объясни простыми словами, как работают нейросети и большие языковые модели, в 4-5 предложениях.")
    with col3:
        if st.button("📚 План подготовки к экзамену"):
            ask_wei("Составь короткий и эффективный план подготовки к экзамену за 2 недели.")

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
    prompt = st.text_input("Введите вопрос или ответ на тест...")
    submitted = st.form_submit_button("Отправить ➤")

if submitted and prompt:
    ask_wei(prompt)
