import os
from flask import Flask, flash, redirect, render_template, request, url_for
from config import Config
from models import Task, db

# Initialize the Flask application
app = Flask(__name__)

# Load configuration settings (SECRET_KEY, PostgreSQL URI, etc.) from config.py
app.config.from_object(Config)

# Connect the SQLAlchemy database instance to this Flask app
db.init_app(app)

# Create all database tables defined in models.py if they do not exist yet.
# app.app_context() gives SQLAlchemy access to the app's database configuration.
with app.app_context():
    db.create_all()


@app.route("/", methods=["GET"])
def index():
    """
    Home dashboard route: fetches all saved tasks from PostgreSQL
    and displays them in newest-first order.
    """
    tasks = Task.query.order_by(Task.created_at.desc(), Task.id.desc()).all()

    # Calculate summary counts for the dashboard header
    total_count = len(tasks)
    completed_count = sum(1 for task in tasks if task.completed)
    pending_count = total_count - completed_count

    return render_template(
        "index.html",
        tasks=tasks,
        total_count=total_count,
        completed_count=completed_count,
        pending_count=pending_count,
    )


@app.route("/add", methods=["POST"])
def add_task():
    """
    Create route: validates form input and inserts a new Task into PostgreSQL.
    """
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()

    if not title:
        flash("Task title is required.", "error")
        return redirect(url_for("index"))

    if len(title) > 150:
        flash("Task title must be 150 characters or fewer.", "error")
        return redirect(url_for("index"))

    new_task = Task(
        title=title,
        description=description if description else None,
        completed=False,
    )

    # Stage the new task and commit the transaction to PostgreSQL
    db.session.add(new_task)
    db.session.commit()

    flash(f'Task "{new_task.title}" added successfully.', "success")
    return redirect(url_for("index"))


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id: int):
    """
    Update route: toggles a task's status between Pending and Completed.
    """
    task = db.get_or_404(Task, task_id)
    task.completed = not task.completed
    db.session.commit()

    new_status = "completed" if task.completed else "pending"
    flash(f'Task "{task.title}" marked as {new_status}.', "success")
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id: int):
    """
    Delete route: permanently removes a task from PostgreSQL.
    """
    task = db.get_or_404(Task, task_id)
    deleted_title = task.title

    db.session.delete(task)
    db.session.commit()

    flash(f'Task "{deleted_title}" deleted.', "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Read host, port, and debug mode from environment variables for Docker readiness
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "False").lower() in ("true", "1", "yes")

    app.run(host=host, port=port, debug=debug)
