import streamlit as st

st.title("🎓 Student Result Analyzer")

name = st.text_input("Student Name")

col1, col2, col3 = st.columns(3)

with col1:
    maths = st.number_input("Maths", 0, 100)

with col2:
    physics = st.number_input("Physics", 0, 100)

with col3:
    python_mark = st.number_input("Python", 0, 100)

if st.button("Calculate Result"):

    total = maths + physics + python_mark
    average = total / 3

    if average >= 90:
        grade = "A+"
    elif average >= 80:
        grade = "A"
    elif average >= 70:
        grade = "B"
    elif average >= 60:
        grade = "C"
    elif average >= 50:
        grade = "D"
    else:
        grade = "F"

    st.subheader("Result")

    st.write("Student:", name)
    st.write("Total:", total)
    st.write("Average:", round(average, 2))
    st.write("Grade:", grade)

    if average >= 50:
        st.success("PASS")
    else:
        st.error("FAIL")