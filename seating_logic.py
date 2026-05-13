from collections import defaultdict, deque

def generate_seating(students, classrooms, capacity):
    """
    Generates classroom-wise seating arrangement with anti-cheating rules.

    Parameters:
    students (list): List of student documents from MongoDB
    classrooms (int): Number of classrooms
    capacity (int): Benches per classroom

    Returns:
    dict: Classroom-wise seating arrangement
    """

    # -----------------------------
    # Group students by branch
    # -----------------------------
    branch_groups = defaultdict(deque)
    for student in students:
        branch_groups[student["branch"]].append(student)

    branches = list(branch_groups.keys())

    # -----------------------------
    # Create ordered student list
    # -----------------------------
    ordered_students = []

    # If only one branch → normal seating
    if len(branches) == 1:
        ordered_students = list(branch_groups[branches[0]])

    # Multiple branches → alternate branch-wise seating
    else:
        while any(branch_groups.values()):
            for branch in branches:
                if branch_groups[branch]:
                    ordered_students.append(branch_groups[branch].popleft())

    # -----------------------------
    # Assign students to classrooms
    # -----------------------------
    seating_plan = {}
    index = 0

    for room in range(1, classrooms + 1):
        room_key = f"Classroom {room}"
        seating_plan[room_key] = []

        for bench in range(1, capacity + 1):
            if index >= len(ordered_students):
                break

            student = ordered_students[index]
            seating_plan[room_key].append({
                "bench_no": bench,
                "roll_no": student["roll_no"],
                "name": student["name"],
                "branch": student["branch"],
                "year": student["year"]
            })

            index += 1

    return seating_plan
