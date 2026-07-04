# ==========================================
# Helper Functions
# ==========================================

def percentage(score, out_of):
    """
    Returns a percentage.
    Example:
    8 / 10 = 80%
    """

    if out_of == 0:
        return 0

    return (score / out_of) * 100


# ==========================================
# Best X of Y
# ==========================================

def get_best_items(items, best_items):

    grades = []

    for item in items:

        percent = percentage(
            item.score,
            item.out_of
        )

        grades.append({
            "item": item,
            "percentage": percent
        })

    grades.sort(
        key=lambda x: x["percentage"],
        reverse=True
    )

    counted = grades[:best_items]

    dropped = grades[best_items:]

    return counted, dropped


# ==========================================
# Category Calculation
# ==========================================

def calculate_category(category):

    counted, dropped = get_best_items(
        category.items,
        category.best_items
    )

    if len(counted) == 0:

        average = 0

    else:

        average = (
            sum(
                x["percentage"]
                for x in counted
            )
            / len(counted)
        )

    contribution = average * category.weight / 100

    return {

        "name": category.name,

        "weight": category.weight,

        "average": round(average, 2),

        "contribution": round(contribution, 2),

        "counted": counted,

        "dropped": dropped

    }


# ==========================================
# Coursework Calculation
# ==========================================

def calculate_coursework(scheme):

    total = 0

    categories = []

    for category in scheme.categories:

        result = calculate_category(category)

        categories.append(result)

        total += result["contribution"]

    return round(total, 2), categories


# ==========================================
# Needed On Final
# ==========================================

def needed_on_final(
    coursework,
    final_weight,
    target
):

    remaining = target - coursework

    needed = (remaining / final_weight) * 100

    if needed < 0:
        return 0

    if needed > 100:
        return "Impossible"

    return round(needed, 2)


# ==========================================
# GPA Conversion (Future Feature)
# ==========================================

def percentage_to_gpa(mark):

    if mark >= 90:
        return 4.0
    elif mark >= 85:
        return 3.7
    elif mark >= 80:
        return 3.3
    elif mark >= 75:
        return 3.0
    elif mark >= 70:
        return 2.7
    elif mark >= 65:
        return 2.4
    elif mark >= 60:
        return 2.0
    else:
        return 0.0
    