from flask import Flask, render_template, request, redirect, jsonify
from datetime import datetime

from models import (
    db,
    Task,
    Course,
    Note,
    GradeScheme,
    GradeCategory,
    GradeItem
)

from calculations import (
    calculate_coursework,
    calculate_category,
    needed_on_final
)

app = Flask(__name__)

# ==========================
# DATABASE
# ==========================

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///studyhub.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# ==========================
# DASHBOARD
# ==========================

@app.route("/")
def home():

    total_tasks = Task.query.count()

    completed_tasks = Task.query.filter_by(
        completed=True
    ).count()

    pending_tasks = total_tasks - completed_tasks

    progress = 0

    if total_tasks > 0:
        progress = round(
            completed_tasks / total_tasks * 100
        )

    upcoming_tasks = (
        Task.query
        .filter_by(completed=False)
        .order_by(Task.due_date)
        .limit(5)
        .all()
    )

    return render_template(
        "dashboard.html",
        tasks=upcoming_tasks,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        progress=progress
    )


# ==========================
# TASKS
# ==========================

@app.route("/tasks")
def tasks():

    tasks = (
        Task.query
        .order_by(Task.due_date)
        .all()
    )

    courses = (
        Course.query
        .order_by(Course.name)
        .all()
    )

    return render_template(
        "tasks.html",
        tasks=tasks,
        courses=courses
    )


@app.route("/add-task", methods=["POST"])
def add_task():

    course_id = request.form.get("course_id")

    if course_id == "":
        course_id = None

    task = Task(

        title=request.form["title"],

        due_date=datetime.strptime(
            request.form["due_date"],
            "%Y-%m-%d"
        ).date(),

        priority=request.form["priority"],

        course_id=course_id

    )

    db.session.add(task)

    db.session.commit()

    return redirect("/tasks")


@app.route("/delete-task/<int:id>")
def delete_task(id):

    task = Task.query.get_or_404(id)

    db.session.delete(task)

    db.session.commit()

    return redirect("/tasks")


@app.route("/complete-task/<int:id>")
def complete_task(id):

    task = Task.query.get_or_404(id)

    task.completed = not task.completed

    db.session.commit()

    return redirect("/tasks")


@app.route("/edit-task/<int:id>")
def edit_task(id):

    task = Task.query.get_or_404(id)

    courses = Course.query.order_by(
        Course.name
    ).all()

    return render_template(
        "edit_task.html",
        task=task,
        courses=courses
    )


@app.route("/update-task/<int:id>", methods=["POST"])
def update_task(id):

    task = Task.query.get_or_404(id)

    task.title = request.form["title"]

    task.due_date = datetime.strptime(
        request.form["due_date"],
        "%Y-%m-%d"
    ).date()

    task.priority = request.form["priority"]

    course_id = request.form.get("course_id")

    if course_id == "":
        task.course_id = None
    else:
        task.course_id = int(course_id)

    db.session.commit()

    return redirect("/tasks")


# ==========================
# COURSES
# ==========================

@app.route("/courses")
def courses():

    courses = (
        Course.query
        .order_by(Course.name)
        .all()
    )

    return render_template(
        "courses.html",
        courses=courses
    )


@app.route("/add-course", methods=["POST"])
def add_course():

    course = Course(

        name=request.form["name"],

        instructor=request.form["instructor"],

        color=request.form["color"]

    )

    db.session.add(course)

    db.session.commit()

    return redirect("/courses")
# ==========================
# NOTES
# ==========================

@app.route("/notes")
def notes():

    notes = (
        Note.query
        .order_by(Note.created_at.desc())
        .all()
    )

    courses = (
        Course.query
        .order_by(Course.name)
        .all()
    )

    return render_template(
        "notes.html",
        notes=notes,
        courses=courses
    )


@app.route("/add-note", methods=["POST"])
def add_note():

    note = Note(

        title=request.form["title"],

        content=request.form["content"],

        course_id=request.form["course_id"]

    )

    db.session.add(note)

    db.session.commit()

    return redirect("/notes")


# ==========================
# CALENDAR
# ==========================

@app.route("/calendar")
def calendar():

    return render_template(
        "calendar.html"
    )


@app.route("/calendar-events")
def calendar_events():

    tasks = Task.query.all()

    events = []

    for task in tasks:

        events.append({

            "title": task.title,

            "start": task.due_date.isoformat(),

            "color": task.course.color
            if task.course
            else "#3b82f6"

        })

    return jsonify(events)


# ==========================
# GRADE MANAGER
# ==========================

@app.route("/grades")
def grades():

    courses = (
        Course.query
        .order_by(Course.name)
        .all()
    )

    return render_template(
        "grades.html",
        courses=courses
    )


@app.route("/grades/<int:course_id>")
def grade_manager(course_id):

    course = Course.query.get_or_404(course_id)

    scheme = course.scheme

    return render_template(

        "grade_manager.html",

        course=course,

        scheme=scheme

    )


# ==========================
# GRADE SETUP
# ==========================

@app.route("/grades/<int:course_id>/setup")
def grade_setup(course_id):

    course = Course.query.get_or_404(course_id)

    scheme = course.scheme

    return render_template(

        "grade_setup.html",

        course=course,

        scheme=scheme

    )


@app.route("/save-scheme", methods=["POST"])
def save_scheme():

    course = Course.query.get_or_404(

        request.form["course_id"]

    )

    coursework = float(

        request.form["coursework"]

    )

    final = float(

        request.form["final"]

    )

    if abs((coursework + final) - 100) > 0.01:
     
     return "Coursework + Final must equal 100."

    if course.scheme:

        course.scheme.coursework_weight = coursework

        course.scheme.final_weight = final

    else:

        scheme = GradeScheme(

            coursework_weight=coursework,

            final_weight=final,

            course=course

        )

        db.session.add(scheme)

    db.session.commit()

    return redirect(

        f"/grades/{course.id}"

    )
# ==========================
# ADD CATEGORY
# ==========================

@app.route("/grades/<int:course_id>/components")
def components(course_id):

    course = Course.query.get_or_404(course_id)

    if course.scheme is None:
        return redirect(f"/grades/{course.id}/setup")

    return render_template(
        "components.html",
        course=course,
        scheme=course.scheme
    )


@app.route("/add-category", methods=["POST"])
def add_category():

    scheme = GradeScheme.query.get_or_404(
        request.form["scheme_id"]
    )

    new_weight = float(request.form["weight"])

    used = sum(
        category.weight
        for category in scheme.categories
    )

    if used + new_weight > scheme.coursework_weight:

        return (
            f"Coursework exceeds "
            f"{scheme.coursework_weight}%"
        )

    category = GradeCategory(

        name=request.form["name"],

        weight=new_weight,

        total_items=int(
            request.form["total_items"]
        ),

        best_items=int(
            request.form["best_items"]
        ),

        scheme=scheme

    )

    db.session.add(category)

    db.session.commit()

    for i in range(category.total_items):

        item = GradeItem(

            name=f"{category.name} {i+1}",

            category=category

        )

        db.session.add(item)

    db.session.commit()

    return redirect(
        f"/grades/{scheme.course.id}/components"
    )


# ==========================
# MARKS
# ==========================

@app.route("/grades/<int:course_id>/marks")
def marks(course_id):

    course = Course.query.get_or_404(course_id)

    if course.scheme is None:
        return redirect(
            f"/grades/{course.id}/setup"
        )

    return render_template(

        "marks.html",

        course=course,

        scheme=course.scheme

    )


@app.route("/update-item/<int:item_id>", methods=["POST"])
def update_item(item_id):

    item = GradeItem.query.get_or_404(item_id)

    item.score = float(
        request.form["score"]
    )

    item.out_of = float(
        request.form["out_of"]
    )

    db.session.commit()

    return redirect(

        f"/grades/{item.category.scheme.course.id}/marks"

    )


# ==========================
# ANALYSIS
# ==========================

@app.route("/grades/<int:course_id>/analysis")
def analysis(course_id):

    course = Course.query.get_or_404(course_id)

    if course.scheme is None:
        return redirect(
            f"/grades/{course.id}/setup"
        )

    current, categories = calculate_coursework(
        course.scheme
    )

    return render_template(

        "analysis.html",

        course=course,

        current=current,

        categories=categories,

        need50=needed_on_final(
            current,
            course.scheme.final_weight,
            50
        ),

        need60=needed_on_final(
            current,
            course.scheme.final_weight,
            60
        ),

        need70=needed_on_final(
            current,
            course.scheme.final_weight,
            70
        ),

        need80=needed_on_final(
            current,
            course.scheme.final_weight,
            80
        ),

        need90=needed_on_final(
            current,
            course.scheme.final_weight,
            90
        )

    )


# ==========================
# DELETE CATEGORY
# ==========================

@app.route("/delete-category/<int:id>")
def delete_category(id):

    category = GradeCategory.query.get_or_404(id)

    course_id = category.scheme.course.id

    db.session.delete(category)

    db.session.commit()

    return redirect(
        f"/grades/{course_id}/components"
    )


# ==========================
# HOME
# ==========================

if __name__ == "__main__":

    app.run(
        debug=True
    )
