
from datetime import date, timedelta


def calculate_topic_hours(topic, credit_weightage=1.0, difficult=False):
    """Calculate study hours using difficulty and credit weightage."""

    base_hours = float(topic.get("estimated_hours", 2))
    difficulty = str(topic.get("difficulty", "Medium")).lower()

    difficulty_multiplier = {
        "easy": 0.8,
        "medium": 1.0,
        "hard": 1.5
    }

    multiplier = difficulty_multiplier.get(difficulty, 1.0)

    if difficult:
        multiplier *= 1.5

    total_hours = base_hours * multiplier * credit_weightage

    return max(0.5, round(total_hours, 1))


def _matches_topic(topic_name, unit_name, topic_list):
    """Match topics using topic name or unit and topic combination."""

    return (
        topic_name in topic_list
        or (unit_name, topic_name) in topic_list
    )


def flatten_syllabus(
    syllabus_data,
    credit_weightage=1.0,
    completed_topics=None,
    difficult_topics=None
):
    """Convert syllabus units into a flat list of pending topics."""

    completed_topics = completed_topics or []
    difficult_topics = difficult_topics or []

    all_topics = []

    for unit in syllabus_data.get("units", []):
        unit_name = unit.get("unit_name", "Unit")

        for topic in unit.get("topics", []):
            topic_name = topic.get("topic_name", "Unnamed Topic")

            # Skip completed topics.
            if _matches_topic(
                topic_name, unit_name, completed_topics
            ):
                continue

            # Check whether the topic is difficult.
            is_difficult = _matches_topic(
                topic_name, unit_name, difficult_topics
            )

            hours = calculate_topic_hours(
                topic,
                credit_weightage,
                is_difficult
            )

            all_topics.append({
                "unit": unit_name,
                "topic": topic_name,
                "subtopics": topic.get("subtopics", []),
                "difficulty": topic.get("difficulty", "Medium"),
                "estimated_hours": hours,
                "resource_queries": topic.get("resource_queries", [])
            })

    return all_topics


def build_daily_schedule(slot, daily_hours):
    """Divide weekly topics into daily study tasks."""

    start_date = date.fromisoformat(slot["start_date"])
    end_date = date.fromisoformat(slot["end_date"])

    # Generate study dates, keeping Sunday as a rest day.
    study_dates = []
    current_date = start_date

    while current_date <= end_date:
        if current_date.weekday() != 6:
            study_dates.append(current_date)

        current_date += timedelta(days=1)

    daily_schedule = []
    day_index = 0
    remaining_daily_hours = float(daily_hours)

    for topic in slot["topics"]:
        topic_remaining = float(topic["estimated_hours"])

        while topic_remaining > 0.001:

            if day_index >= len(study_dates):
                raise ValueError(
                    "Weekly topics exceed available daily capacity."
                )

            if remaining_daily_hours <= 0.001:
                day_index += 1

                if day_index >= len(study_dates):
                    raise ValueError(
                        "Weekly topics exceed available daily capacity."
                    )

                remaining_daily_hours = float(daily_hours)

            allocated_hours = min(
                topic_remaining,
                remaining_daily_hours
            )

            current_day = study_dates[day_index].isoformat()

            if (
                not daily_schedule
                or daily_schedule[-1]["date"] != current_day
            ):
                daily_schedule.append({
                    "date": current_day,
                    "tasks": [],
                    "total_hours": 0.0
                })

            daily_schedule[-1]["tasks"].append({
                "topic": topic["topic"],
                "unit": topic.get("unit", ""),
                "hours": round(allocated_hours, 1)
            })

            daily_schedule[-1]["total_hours"] = round(
                daily_schedule[-1]["total_hours"] + allocated_hours,
                1
            )

            topic_remaining = round(
                topic_remaining - allocated_hours, 2
            )

            remaining_daily_hours = round(
                remaining_daily_hours - allocated_hours, 2
            )

    return daily_schedule


def create_weekly_plan(
    syllabus_data,
    exam_date,
    daily_hours,
    credit_weightage=1.0,
    completed_topics=None,
    difficult_topics=None
):
    """Create a weekly study plan with revision time reserved."""

    today = date.today()

    if isinstance(exam_date, str):
        exam_date = date.fromisoformat(exam_date)

    if exam_date <= today:
        raise ValueError("Exam date must be in the future.")

    if daily_hours <= 0:
        raise ValueError(
            "Daily study hours must be greater than zero."
        )

    if credit_weightage <= 0:
        raise ValueError(
            "Credit weightage must be greater than zero."
        )

    total_days = (exam_date - today).days

    if total_days < 14:
        raise ValueError(
            "Please provide at least 14 days before the exam "
            "to allow study and revision."
        )

    # Reserve the final seven days for revision.
    revision_start = exam_date - timedelta(days=7)
    study_end = revision_start - timedelta(days=1)

    # Extract pending syllabus topics.
    topics = flatten_syllabus(
        syllabus_data,
        credit_weightage,
        completed_topics,
        difficult_topics
    )

    if not topics:
        raise ValueError(
            "No pending topics available for scheduling."
        )

    total_required_hours = round(
        sum(topic["estimated_hours"] for topic in topics), 1
    )

    # Create weekly study slots.
    study_slots = []

    current_start = today
    week_number = 1

    while current_start <= study_end:

        current_end = min(
            current_start + timedelta(days=6),
            study_end
        )

        # Count actual study days, excluding Sundays.
        study_days = 0
        check_date = current_start

        while check_date <= current_end:
            if check_date.weekday() != 6:
                study_days += 1

            check_date += timedelta(days=1)

        capacity = round(
            study_days * daily_hours, 1
        )

        study_slots.append({
            "week": week_number,
            "start_date": current_start.isoformat(),
            "end_date": current_end.isoformat(),
            "focus": f"Study Week {week_number}",
            "topics": [],
            "total_hours": 0.0,
            "capacity_hours": capacity
        })

        current_start = current_end + timedelta(days=1)
        week_number += 1

    total_available_hours = round(
        sum(slot["capacity_hours"] for slot in study_slots), 1
    )

    # Allocate topics sequentially in original syllabus order.
    # Never return to an earlier week after moving forward.

    unscheduled_topics = []
    slot_index = 0

    for topic in topics:

        topic_hours = topic["estimated_hours"]
        placed = False

        while slot_index < len(study_slots):

            current_slot = study_slots[slot_index]

            remaining_capacity = round(
                current_slot["capacity_hours"]
                - current_slot["total_hours"],
                1
            )

            if topic_hours <= remaining_capacity:

                current_slot["topics"].append(topic)

                current_slot["total_hours"] = round(
                    current_slot["total_hours"] + topic_hours,
                    1
                )

                placed = True
                break

            # Move to the next week if this topic does not fit.
            slot_index += 1

        if not placed:
            unscheduled_topics.append({
                "unit": topic["unit"],
                "topic": topic["topic"],
                "estimated_hours": topic_hours,
                "reason": "Not enough remaining study capacity."
            })

    # Prepare the weekly roadmap with daily schedules.
    weeks = []

    for slot in study_slots:

        if not slot["topics"]:
            continue

        weeks.append({
            "week": slot["week"],
            "start_date": slot["start_date"],
            "end_date": slot["end_date"],
            "focus": slot["focus"],
            "topics": slot["topics"],
            "total_hours": slot["total_hours"],
            "daily_schedule": build_daily_schedule(
                slot, daily_hours
            )
        })

    # Calculate revision and mock-test hours.
    revision_capacity = round(daily_hours * 6, 1)

    revision_hours = round(
        revision_capacity / 2, 1
    )

    mock_hours = round(
        revision_capacity - revision_hours, 1
    )

    # Prepare revision topics.
    revision_topics = [
        {
            "topic": "Revise all syllabus topics",
            "unit": "Revision",
            "estimated_hours": revision_hours,
            "difficulty": "Revision"
        },
        {
            "topic": "Practice mock tests and previous questions",
            "unit": "Practice",
            "estimated_hours": mock_hours,
            "difficulty": "Practice"
        }
    ]

    # Add the final revision week with its daily schedule.
    revision_slot = {
        "start_date": revision_start.isoformat(),
        "end_date": (exam_date - timedelta(days=1)).isoformat(),
        "topics": revision_topics
    }

    weeks.append({
        "week": len(weeks) + 1,
        "start_date": revision_start.isoformat(),
        "end_date": (exam_date - timedelta(days=1)).isoformat(),
        "focus": "Revision and Mock Tests",
        "topics": revision_topics,
        "total_hours": revision_capacity,
        "daily_schedule": build_daily_schedule(
            revision_slot, daily_hours
        )
    })

    # Check whether any topics remain unscheduled.
    overloaded = len(unscheduled_topics) > 0

    return {
        "subject": syllabus_data.get(
            "subject", "Your Subject"
        ),
        "exam_date": exam_date.isoformat(),
        "total_weeks": len(weeks),
        "daily_hours": daily_hours,
        "total_required_hours": total_required_hours,
        "total_available_hours": total_available_hours,
        "is_overloaded": overloaded,
        "unscheduled_topics": unscheduled_topics,
        "weeks": weeks
    }
