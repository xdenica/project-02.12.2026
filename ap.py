import streamlit as st
import pandas as pd

# Настройки на страницата
st.set_page_config(
    page_title="Учителски Асистент", 
    page_icon="📚", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Персонализиран CSS дизайн
st.markdown("""
<style>
    .stApp {
        background-color: #f8f9fa;
    }
    h1, h2, h3 {
        color: #1e3d59;
        font-family: 'Helvetica Neue', sans-serif;
    }
    [data-testid="stSidebar"] {
        background-color: #1e3d59;
        color: white;
    }
    [data-testid="stSidebar"] .stRadio label {
        color: white !important;
        font-weight: 500;
        font-size: 16px;
    }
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
    div.stExpander {
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        background-color: white;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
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
    st.session_state.messages = [
        {"role": "assistant", "content": "Здравейте! Аз съм вашият учителски асистент. Мога да ви помогна с идеи за уроци, тестове, методики, както и да направя справка за вашите ученици и оценки. Как мога да помогна днес?"}
    ]

# Функция за интелигентни отговори на чатбота без външно API
def get_teacher_bot_response(prompt):
    text = prompt.lower()
    
    # Справка за ученици
    if any(word in text for word in ["ученици", "списък", "клас", "колко ученика"]):
        count = len(st.session_state.students)
        if count == 0:
            return "В момента нямате добавени ученици. Можете да ги добавите от секция **👥 Ученици**."
        students_list = ", ".join(st.session_state.students)
        return f"Имате регистрирани **{count}** ученици: {students_list}."

    # Справка за оценки и среден успех
    if any(word in text for word in ["оценки", "успех", "среден", "дневник"]):
        if not st.session_state.grades:
            return "Все още няма въведени оценки. Отидете в **📝 Оценки**, за да добавите."
        df = pd.DataFrame(st.session_state.grades)
        avg = df["Оценка"].mean()
        return f"Общият брой въведени оценки е **{len(df)}**, а средният успех на класа е **{avg:.2f}**."

    # Справка за уроци
    if any(word in text for word in ["уроци", "план", "програма", "предстоящи"]):
        if not st.session_state.lessons:
            return "Нямате планирани уроци. Можете да създадете план в секция **📖 Уроци**."
        lessons_info = "\n".join([f"- **{l['Дата']}**: {l['Тема']}" for l in st.session_state.lessons])
        return f"Ето вашите планирани уроци:\n{lessons_info}"

    # Помощ за структура на урок
    if any(word in text for word in ["структура", "как да направя урок", "методика", "идея за урок"]):
        return (
            "Ето една ефективна структура за 45-минутен интерактивен урок:\n"
            "1. **Загрявка (5 мин):** Кратък въпрос, загадка или бърз преговор.\n"
            "2. **Нов материал (15 мин):** Обяснение с визуални примери и реални ситуации.\n"
            "3. **Практическа работа / Групова задача (15 мин):** Учениците работят по двойки или в екип.\n"
            "4. **Обратна връзка и обобщение (10 мин):** Кратък куиз или въпроси за проверка на наученото."
        )

    # Помощ за тест или изпитване
    if any(word in text for word in ["тест", "контролно", "изпитване", "въпроси"]):
        return (
            "Съвет за балансирано контролно или тест:\n"
            "- **50%** въпроси с избираем отговор (проверка на основни знания)\n"
            "- **30%** задачи с кратък свободен отговор (разбиране и прилагане)\n"
            "- **20%** казус или творческа задача (критично мислене)\n"
            "Това дава шанс на всички ученици да покажат какво знаят, като същевременно отличава отличниците."
        )

    # Мотивация и дисциплина
    if any(word in text for word in ["дисциплина", "внимание", "шум", "мотивация", "трудни ученици"]):
        return (
            "Три изпитани техники за задържане на вниманието в час:\n"
            "- **Правилото на 10-те минути:** Сменяйте дейността на всеки 10-12 минути (слушане → писане → дискусия).\n"
            "- **Точна роля:** Дайте отговорна задача на най-активните или разсеяни ученици.\n"
            "- **Позитивна обратна връзка:** Отбелязвайте публично малките успехи, а забележките правете насаме."
        )

    # Поздрав
    if any(word in text for word in ["здравей", "здрасти", "привет", "добър ден"]):
        return "Здравейте! Готов съм да ви съдействам с организацията на часовете, идеи за тестове или справка за класа."

    # Общ полезен отговор
    return (
        "Мога да ви помогна със следните неща:\n"
        "- **Справки от дневника:** Попитайте ме *„Колко ученици имам?“*, *„Какъв е средният успех?“* или *„Какви уроци имам?“*\n"
        "- **Педагогически съвети:** Попитайте за *„идея за урок“*, *„структура на тест“* или *„техники за дисциплина и мотивация“*."
    )

# Странично меню за навигация
st.sidebar.title("📚 Меню")
menu = st.sidebar.radio("Изберете секция:", ["🤖 Чатбот", "👥 Ученици", "📝 Оценки", "📖 Уроци"])

if menu == "🤖 Чатбот":
    st.title("🤖 Чатбот Асистент за Учители")
    st.markdown("Попитайте за идеи за уроци, тестове, дисциплина или направете бърза справка за вашите ученици и оценки.")

    # Показване на историята на чата
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Напишете въпрос (напр. 'Какъв е средният успех?' или 'Идея за урок')..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        bot_response = get_teacher_bot_response(prompt)
        st.session_state.messages.append({"role": "assistant", "content": bot_response})
        with st.chat_message("assistant"):
            st.markdown(bot_response)

elif menu == "👥 Ученици":
    st.title("👥 Управление на Ученици")
    
    with st.form("add_student_form"):
        new_student = st.text_input("Име и Фамилия на ученика")
        submit_student = st.form_submit_button("Добави ученик")
        
        if submit_student:
            if new_student.strip() and new_student.strip() not in st.session_state.students:
                st.session_state.students.append(new_student.strip())
                st.success(f"Ученикът {new_student.strip()} е добавен успешно!")
            elif new_student.strip() in st.session_state.students:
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
            grade = st.number_input("Оценка", min_value=2.0, max_value=6.0, step=0.5, value=6.0)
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
