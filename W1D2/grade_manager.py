
# ==========================================
# STUDENT MANAGEMENT SYSTEM
# ==========================================

students = []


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


# Function 2: Add student details
def add_student():

    n = int(input("\nHow many students do you want to add? "))

    for i in range(n):

        print(f"\nEnter details for student {i+1}")

        name = input("Enter student first name: ").strip()

        father = ""
        mother = ""

        # Check whether first name already exists
        same_name = [
            s for s in students
            if s["name"].lower() == name.lower()
        ]

        if len(same_name) > 0:

            print("Duplicate first name found!")

            father = input("Enter father's name: ").strip()

            # Check whether father name also matches
            same_father = [
                s for s in same_name
                if s["father"].lower() == father.lower()
            ]

            if len(same_father) > 0:

                print("Same first name and father name found!")

                mother = input("Enter mother's name: ").strip()

        # Validate marks
        while True:

            try:
                mark = int(input("Enter mark (0-100): "))

                if 0 <= mark <= 100:
                    break
                else:
                    print("Invalid mark! Enter between 0 and 100.")

            except ValueError:
                print("Please enter a valid number.")

        # Store student details
        students.append({
            "name": name,
            "father": father,
            "mother": mother,
            "mark": mark
        })

        print(f"{name} added successfully!")


# Function 3: Display student results
def show_results():

    if len(students) == 0:
        print("\nNo student records available.")
        return

    print("\n" + "=" * 65)
    print("                 STUDENT RESULTS")
    print("=" * 65)

    print(f"{'Student Name':<40} {'Mark':>8} {'Grade':>8}")
    print("-" * 65)

    marks = []

    for student in students:

        # Combine names without showing father/mother labels
        full_name = " ".join(
            part for part in [
                student["name"],
                student["father"],
                student["mother"]
            ] if part
        )

        mark = student["mark"]
        grade = get_grade(mark)

        marks.append(mark)

        print(f"{full_name:<40} {mark:>8} {grade:>8}")

    print("-" * 65)

    # Calculate statistics
    average = sum(marks) / len(marks)
    highest = max(marks)
    lowest = min(marks)

    print(f"\nTotal Students : {len(students)}")
    print(f"Average Mark   : {average:.2f}")
    print(f"Highest Mark   : {highest}")
    print(f"Lowest Mark    : {lowest}")

    print("=" * 65)


# Function 4: Main menu
while True:

    print("\n========== STUDENT MANAGEMENT ==========")
    print("1. Add Students")
    print("2. Show Results")
    print("3. Exit")
    print("========================================")

    choice = input("Enter your choice (1-3): ").strip()

    if choice == "1":

        add_student()

    elif choice == "2":

        show_results()

    elif choice == "3":

        print("Thank you! Exiting the application.")
        break

    else:

        print("Invalid choice! Please select 1, 2 or 3.")
