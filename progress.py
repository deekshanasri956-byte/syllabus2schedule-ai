
from database import (
    initialize_database,
    update_topic_status,
    get_all_progress
)

from planner import create_weekly_plan


def initialize_progress():
    """Initialize the progress database."""
    initialize_database()


def mark_topic_completed(unit_name, topic_name):
    update_topic_status(unit_name, topic_name, "Completed")


def mark_topic_difficult(unit_name, topic_name):
    update_topic_status(unit_name, topic_name, "Difficult")


def mark_topic_pending(unit_name, topic_name):
    update_topic_status(unit_name, topic_name, "Pending")


def get_progress_summary(syllabus_data=None):
    """Calculate progress for the current syllabus."""

    progress = get_all_progress()

    saved_statuses = {
        (item["unit_name"], item["topic_name"]): item["status"]
        for item in progress
    }

    syllabus_topics = []

    if syllabus_data:
        for unit in syllabus_data.get("units", []):
            unit_name = unit.get("unit_name", "Unit")

            for topic in unit.get("topics", []):
                topic_name = topic.get("topic_name", "Unnamed Topic")
                syllabus_topics.append((unit_name, topic_name))

    total = len(syllabus_topics)

    completed = sum(
        1 for key in syllabus_topics
        if saved_statuses.get(key) == "Completed"
    )

    difficult = sum(
        1 for key in syllabus_topics
        if saved_statuses.get(key) == "Difficult"
    )

    pending = total - completed - difficult

    percentage = (
        round(completed / total * 100, 2)
        if total else 0
    )

    return {
        "total_tracked": total,
        "completed": completed,
        "difficult": difficult,
        "pending": pending,
        "completion_percentage": percentage
    }


def recalculate_study_plan(
    syllabus_data,
    exam_date,
    daily_hours,
    credit_weightage=1.0
):
    """Regenerate the plan using current syllabus progress."""

    progress = get_all_progress()

    # Build a lookup using both unit and topic names.
    saved_statuses = {
        (item["unit_name"], item["topic_name"]): item["status"]
        for item in progress
    }

    completed_topics = []
    difficult_topics = []

    # Only use progress belonging to the current syllabus.
    for unit in syllabus_data.get("units", []):

        unit_name = unit.get("unit_name", "Unit")

        for topic in unit.get("topics", []):

            topic_name = topic.get("topic_name", "Unnamed Topic")

            status = saved_statuses.get(
                (unit_name, topic_name),
                "Pending"
            )

            if status == "Completed":
                completed_topics.append((unit_name, topic_name))

            elif status == "Difficult":
                difficult_topics.append((unit_name, topic_name))

    updated_plan = create_weekly_plan(
        syllabus_data=syllabus_data,
        exam_date=exam_date,
        daily_hours=daily_hours,
        credit_weightage=credit_weightage,
        completed_topics=completed_topics,
        difficult_topics=difficult_topics
    )

    return updated_plan
