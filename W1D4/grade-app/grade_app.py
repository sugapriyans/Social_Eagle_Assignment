import streamlit as st


# Function 1: Assign grade based on marks
def get_grade(mark):

    if mark >= 90:
        return "A"
    elif mark >= 80:
        return "B"
    elif mark >= 70:
        return "C"
    elif mark >= 60:
        return "D"
    else:
        return "E"


# Initialize student storage
if "students" not in st.session_state:
    st.session_state.students = []

# Application title
st.title("Student Grade Manager")

# Student input form
with st.form("student_form"):

    name = st.text_input("Enter Student Name")

    mark = st.number_input(
        "Enter Mark",
        min_value=0,
        max_value=100,
        step=1
    )

    submitted = st.form_submit_button("Add Student")

    # Handle Add Student button
if submitted:

    name = name.strip()

    if name == "":
        st.error("Please enter student name.")

    else:

        # Check whether first name already exists
        same_name = [
            s for s in st.session_state.students
            if s["name"].lower() == name.lower()
        ]

        if len(same_name) > 0:

            st.warning("Duplicate first name found!")

            # Temporarily store student details
            st.session_state.pending_student = {
                "name": name,
                "father": "",
                "mother": "",
                "mark": mark
            }

            st.session_state.duplicate_stage = "father"

        else:

            # Store student directly
            st.session_state.students.append({
                "name": name,
                "father": "",
                "mother": "",
                "mark": mark
            })

            st.success(f"{name} added successfully!")

# Ask for father's name if first name is duplicated
if st.session_state.get("duplicate_stage") == "father":

    with st.form("father_form"):

        father = st.text_input("Enter Father's Name")

        father_submitted = st.form_submit_button("Submit Father's Name")

        if father_submitted:

            father = father.strip()

            if father == "":
                st.error("Please enter father's name.")

            else:

                pending = st.session_state.pending_student

                # Find students with matching first and father's name
                same_father = [
                    s for s in st.session_state.students
                    if s["name"].lower() == pending["name"].lower()
                    and s["father"].lower() == father.lower()
                ]

                if len(same_father) > 0:

                    st.warning("Same first name and father name found!")

                    pending["father"] = father

                    st.session_state.duplicate_stage = "mother"

                else:

                    pending["father"] = father

                    st.session_state.students.append(pending)

                    st.success(
                        f"{pending['name']} added successfully!"
                    )

                    st.session_state.pop("pending_student")
                    st.session_state.pop("duplicate_stage")

# Ask for mother's name if first name and father's name are duplicated
if st.session_state.get("duplicate_stage") == "mother":

    with st.form("mother_form"):

        mother = st.text_input("Enter Mother's Name")

        mother_submitted = st.form_submit_button("Submit Mother's Name")

        if mother_submitted:

            mother = mother.strip()

            if mother == "":
                st.error("Please enter mother's name.")

            else:

                pending = st.session_state.pending_student

                # Check whether all three names match
                same_mother = [
                    s for s in st.session_state.students
                    if s["name"].lower() == pending["name"].lower()
                    and s["father"].lower() == pending["father"].lower()
                    and s["mother"].lower() == mother.lower()
                ]

                pending["mother"] = mother

                # Accept the student even if all three names match
                if len(same_mother) > 0:
                    st.warning("Exact duplicate student found. Accepting the record.")

                st.session_state.students.append(pending)

                st.success(
                    f"{pending['name']} added successfully!"
                )

                # Clear temporary student details
                st.session_state.pop("pending_student")
                st.session_state.pop("duplicate_stage")


# Display student results
st.header("Student Results")

if len(st.session_state.students) == 0:

    st.info("No student records available.")

else:

    student_data = []

    for student in st.session_state.students:

        # Combine student, father and mother names
        full_name = " ".join(
            part for part in [
                student["name"],
                student["father"],
                student["mother"]
            ] if part
        )

        student_data.append({
            "Student Name": full_name,
            "Mark": student["mark"],
            "Grade": get_grade(student["mark"])
        })

    # Display results as a table
    st.table(student_data)


# Display class statistics
st.header("Class Statistics")

if len(st.session_state.students) > 0:

    # Collect all student marks
    marks = [
        student["mark"]
        for student in st.session_state.students
    ]

    # Calculate statistics
    average = sum(marks) / len(marks)
    highest = max(marks)
    lowest = min(marks)

    # Create three columns
    col1, col2, col3 = st.columns(3)

    # Display metrics
    col1.metric("Class Average", f"{average:.2f}")
    col2.metric("Highest Mark", highest)
    col3.metric("Lowest Mark", lowest)