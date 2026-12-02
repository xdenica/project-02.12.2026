import os
import streamlit as st
import pandas as pd

# Защитен импорт на Google GenAI, за да се избегне срив при липса на библиотеката
try:
    from google import genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

# Настройки на страницата (Трябва да е първата Streamlit команда)
st.set_page_config(
    page_title="Учителски Асистент", 
    page_icon="📚", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Персонализиран CSS дизайн за красив външен вид
st.markdown("""
<style>
    /* Основни цветове и фон */
    .stApp {
        background-color: #f8f9fa;
    }
    
    /* Стил за заглавията */
    h1, h2, h3 {
        color: #1e3d59;
        font-family: 'Helvetica Neue', sans-serif;
    }
    
    /* Странична лента (Sidebar) */
    [data-testid="stSidebar"] {
        background-color: #1e3d59;
        color: white;
    }
    
    [data-testid="stSidebar"] .stRadio label {
        color: white !important;
        font-weight: 500;
        font-size: 16px;
    }
    
    /* Бутони */
    .stButton>button {
        background-color: #17b978;
        color: white;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        border: none;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        background-color: #149360;
        box-shadow: 0 4px 12px rgba(23, 185, 120, 0.3);
    }
    
    /* Карти и контейнери */
    div.stExpander {
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        background-color: white;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }
    
    /* Успешни съобщения */
    .stSuccess {
        background-color: #d4edda;
        color: #155724;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Инициализация на сесията за съхранение на данни
if 'students' not in st.session_state:
    st.session_state.students = []
if 'grades' not in st.session_state:
    st.session_state.grades = []
if 'lessons' not in st.session_state:
    st.session_state.lessons = []
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Странично меню за навигация
st.sidebar.title("📚 Меню")
menu = st.sidebar.radio("Изберете секция:", ["🤖 Чатбот", "👥 Ученици", "📝 Оценки", "📖 Уроци"])

if menu == "🤖 Чатбот":
    st.title("🤖 Чатбот Асистент за Учители")
    st.markdown("Задайте въпрос относно преподаването, методики или административни задачи.")
    
    if not GEMINI_AVAILABLE:
        st.error("⚠️ Библиотеката `google-genai` не е инсталирана или листвана в `requirements.txt`. Моля, добавете `google-genai` към вашите изисквания в Streamlit Cloud.")
    else:
        # Вземане на API ключа от системните променливи или чрез поле за въвеждане
        api_key = os.environ.get("GEMINI_API_KEY")
        
        if not api_key:
            st.warning("⚠️ Моля, въведете вашия Gemini API ключ, за да може чатботът да отговаря.")
            api_key = st.text_input("Gemini API Key:", type="password")

        client = None
        if api_key:
            try:
                client = genai.Client(api_key=api_key)
            except Exception as e:
                st.error(f"Грешка при инициализация на клиента: {e}")

        # Показване на историята на чата
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        if prompt := st.chat_input("Напишете вашето съобщение тук..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            if client:
                with st.chat_message("assistant"):
                    with st.spinner("Мисля си..."):
                        try:
                            response = client.models.generate_content(
                                model="gemini-2.5-flash",
                                contents=prompt,
                            )
                            bot_response = response.text
                            st.markdown(bot_response)
                            st.session_state.messages.append({"role": "assistant", "content": bot_response})
                        except Exception as e:
                            error_msg = f"Възникна грешка при връзката с AI: {e}"
                            st.error(error_msg)
                            st.session_state.messages.append({"role": "assistant", "content": error_msg})
            else:
                warning_msg = "Моля, въведете валиден API ключ, за да продължите."
                st.warning(warning_msg)
                st.session_state.messages.append({"role": "assistant", "content": warning_msg})
                with st.chat_message("assistant"):
                    st.markdown(warning_msg)

elif menu == "👥 Ученици":
    st.title("👥 Управление на Ученици")
    
    with st.form("add_student_form"):
        new_student = st.text_input("Име и Фамилия на ученика")
        submit_student = st.form_submit_button("Добави ученик")
        
        if submit_student:
            if new_student.strip() and new_student not in st.session_state.students:
                st.session_state.students.append(new_student.strip())
                st.success(f"Ученикът {new_student} е добавен успешно!")
            elif new_student in st.session_state.students:
                st.warning("Този ученик вече съществува.")
            else:
                st.error("Моля, въведете валидно име.")

    st.subheader("📋 Списък с ученици")
    if st.session_state.students:
        for idx, student in enumerate(st.session_state.students, 1):
            st.markdown(f"**{idx}.** {student}")
    else:
        st.info("Няма добавени ученици засега.")

elif menu == "📝 Оценки":
    st.title("📝 Добавяне и Преглед на Оценки")
    
    if not st.session_state.students:
        st.warning("⚠️ Моля, първо добавете ученици от меню 'Ученици'.")
    else:
        with st.form("add_grade_form"):
            selected_student = st.selectbox("Изберете ученик", st.session_state.students)
            subject = st.text_input("Предмет (напр. Български език, Математика)")
            grade = st.number_input("Оценка", min_value=2.0, max_value=6.0, step=0.5)
            submit_grade = st.form_submit_button("Добави оценка")
            
            if submit_grade:
                if subject.strip():
                    st.session_state.grades.append({
                        "Ученик": selected_student,
                        "Предмет": subject.strip(),
                        "Оценка": grade
                    })
                    st.success("Оценката е добавена успешно!")
                else:
                    st.error("Моля, въведете предмет.")

    st.subheader("📊 Дневник с оценки")
    if st.session_state.grades:
        df_grades = pd.DataFrame(st.session_state.grades)
        st.dataframe(df_grades, use_container_width=True)
    else:
        st.info("Няма въведени оценки засега.")

elif menu == "📖 Уроци":
    st.title("📖 Планиране на Уроци")
    
    with st.form("add_lesson_form"):
        lesson_title = st.text_input("Тема на урока")
        lesson_date = st.date_input("Дата на провеждане")
        lesson_desc = st.text_area("Кратко описание, цели или план на урока")
        submit_lesson = st.form_submit_button("Запази урок")
        
        if submit_lesson:
            if lesson_title.strip():
                st.session_state.lessons.append({
                    "Тема": lesson_title.strip(),
                    "Дата": lesson_date.strftime("%d.%m.%Y"),
                    "Описание": lesson_desc
                })
                st.success("Урокът е запазен успешно!")
            else:
                st.error("Моля, въведете тема на урока.")

    st.subheader("📅 Предстоящи уроци")
    if st.session_state.lessons:
        for lesson in st.session_state.lessons:
            with st.expander(f"📌 {lesson['Дата']} – {lesson['Тема']}"):
                st.write(lesson['Описание'])
    else:
        st.info("Няма планирани уроци засега.")
