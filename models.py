from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


# ==========================================
# Course
# ==========================================

class Course(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    instructor = db.Column(db.String(100))

    color = db.Column(db.String(20), default="#3b82f6")

    def __repr__(self):
        return f"<Course {self.name}>"


# ==========================================
# Tasks
# ==========================================

class Task(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(100), nullable=False)

    due_date = db.Column(db.Date)

    priority = db.Column(db.String(20))

    completed = db.Column(db.Boolean, default=False)

    course_id = db.Column(
        db.Integer,
        db.ForeignKey("course.id")
    )

    course = db.relationship(
        "Course",
        backref=db.backref("tasks", lazy=True)
    )


# ==========================================
# Notes
# ==========================================

class Note(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(150), nullable=False)

    content = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp()
    )

    course_id = db.Column(
        db.Integer,
        db.ForeignKey("course.id")
    )

    course = db.relationship(
        "Course",
        backref=db.backref("notes", lazy=True)
    )


# ==========================================
# Grade Scheme
# ==========================================

class GradeScheme(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    coursework_weight = db.Column(
        db.Float,
        nullable=False
    )

    final_weight = db.Column(
        db.Float,
        nullable=False
    )

    course_id = db.Column(
        db.Integer,
        db.ForeignKey("course.id"),
        unique=True
    )

    course = db.relationship(
        "Course",
        backref=db.backref(
            "scheme",
            uselist=False
        )
    )


# ==========================================
# Grade Categories
# ==========================================

class GradeCategory(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))

    weight = db.Column(db.Float)

    total_items = db.Column(db.Integer)

    best_items = db.Column(db.Integer)

    display_order = db.Column(
        db.Integer,
        default=0
    )

    scheme_id = db.Column(
        db.Integer,
        db.ForeignKey("grade_scheme.id")
    )

    scheme = db.relationship(
        "GradeScheme",
        backref=db.backref(
            "categories",
            lazy=True,
            cascade="all, delete-orphan"
        )
    )


# ==========================================
# Grade Items
# ==========================================

class GradeItem(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))

    score = db.Column(
        db.Float,
        default=0
    )

    out_of = db.Column(
        db.Float,
        default=100
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("grade_category.id")
    )

    category = db.relationship(
        "GradeCategory",
        backref=db.backref(
            "items",
            lazy=True,
            cascade="all, delete-orphan"
        )
    )