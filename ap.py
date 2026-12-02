import streamlit as st
import pandas as pd

# Инициализация на сесията за съхранение на данни
if 'students' not in st.session_state:
    st.session_state.students = []
if 'grades' not in st.session_state:
    st.session_state.grades = []
if 'lessons' not in st.session_state:
    st.session_state.lessons = []
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Настройки на страницата
st.set_page_config(page_title="Учителски Асистент", page_icon="📚", layout="wide")

# Странично меню за навигация
st.sidebar.title("Меню")
menu = st.sidebar.radio("Изберете секция:", ["🤖 Чатбот", "👥 Ученици", "📝 Оценки", "📖 Уроци"])

if menu == "🤖 Чатбот":
    st.title("Чатбот Асистент за Учители")
    st.write("Задайте въпрос относно преподаването, методики или административни задачи.")
    
    # Показване на историята на чата
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Въвеждане на ново съобщение
    if prompt := st.chat_input("Напишете вашето съобщение тук..."):
        # Добавяне и показване на потребителското съобщение
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Генериране на симулиран отговор (тук може да се интегрира OpenAI/Gemini API)
        bot_response = f"Разбрах заявката ви: '{prompt}'. Като виртуален асистент, препоръчвам да проверите секциите за уроци и оценки за днешния график."
        st.session_state.messages.append({"role": "assistant", "content": bot_response})
        with st.chat_message("assistant"):
            st.markdown(bot_response)

elif menu == "👥 Ученици":
    st.title("Управление на Ученици")
    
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

    st.subheader("Списък с ученици")
    if st.session_state.students:
        for idx, student in enumerate(st.session_state.students, 1):
            st.write(f"{idx}. {student}")
    else:
        st.info("Няма добавени ученици.")

elif menu == "📝 Оценки":
    st.title("Добавяне на Оценки")
    
    if not st.session_state.students:
        st.warning("Моля, първо добавете ученици от меню 'Ученици'.")
    else:
        with st.form("add_grade_form"):
            selected_student = st.selectbox("Изберете ученик", st.session_state.students)
            subject = st.text_input("Предмет (напр. Български език, Математика)")
            grade = st.number_input("Оценка", min_value=2.0, max_value=6.0, step=1.0)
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

    st.subheader("Дневник с оценки")
    if st.session_state.grades:
        df_grades = pd.DataFrame(st.session_state.grades)
        st.dataframe(df_grades, use_container_width=True)
    else:
        st.info("Няма въведени оценки.")

elif menu == "📖 Уроци":
    st.title("Планиране на Уроци")
    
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

    st.subheader("Предстоящи уроци")
    if st.session_state.lessons:
        for lesson in st.session_state.lessons:
            with st.expander(f"{lesson['Дата']} - {lesson['Тема']}"):
                st.write(lesson['Описание'])
    else:
        st.info("Няма планирани уроци.")
