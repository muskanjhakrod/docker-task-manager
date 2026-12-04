from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

# Create the SQLAlchemy database instance.
# It is initialized without an app here and attached to the Flask app in app.py.
db = SQLAlchemy()


class Task(db.Model):
    """
    Represents a single task stored in the PostgreSQL 'tasks' table.
    """

    __tablename__ = "tasks"

    # Primary key: auto-incrementing unique integer ID for each task
    id = db.Column(db.Integer, primary_key=True)

    # Short task title (required, up to 150 characters)
    title = db.Column(db.String(150), nullable=False)

    # Longer optional description for task details
    description = db.Column(db.Text, nullable=True)

    # Completion status: False means Pending, True means Completed
    completed = db.Column(db.Boolean, default=False, nullable=False)

    # Timestamp recording when the task was created (stored in UTC)
    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self) -> str:
        status = "Completed" if self.completed else "Pending"
        return f"<Task id={self.id} title={self.title!r} status={status}>"
