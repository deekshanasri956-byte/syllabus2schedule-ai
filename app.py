
import streamlit as st
from datetime import date, timedelta
from urllib.parse import quote_plus

from syllabus_parser import (
    extract_text_from_pdf,
    extract_text_from_txt
)

from ai_agent import analyze_syllabus

from progress import (
    initialize_progress,
    get_progress_summary,
    get_all_progress,
    mark_topic_completed,
    mark_topic_difficult,
    mark_topic_pending,
    recalculate_study_plan
)


# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="Syllabus2Schedule AI",
    page_icon="📚",
    layout="wide"
)

initialize_progress()


# ----------------------------------
# SESSION STATE
# ----------------------------------

if "syllabus_data" not in st.session_state:
    st.session_state.syllabus_data = None

if "study_plan" not in st.session_state:
    st.session_state.study_plan = None

if "exam_date" not in st.session_state:
    st.session_state.exam_date = None

if "daily_hours" not in st.session_state:
    st.session_state.daily_hours = 3.0

if "credit_weightage" not in st.session_state:
    st.session_state.credit_weightage = 1.0


# ----------------------------------
# APPLICATION HEADER
# ----------------------------------

st.title("📚 Syllabus2Schedule AI")

st.subheader(
    "Your Personal AI-Powered Study Planning Assistant"
)

st.write(
    "Upload your college syllabus and let AI create "
    "a personalized weekly study roadmap for your exams."
)

st.divider()


# ----------------------------------
# INPUT SECTION
# ----------------------------------

st.header("1. Enter Your Study Details")

uploaded_file = st.file_uploader(
    "Upload your syllabus (PDF or TXT)",
    type=["pdf", "txt"]
)

pasted_text = st.text_area(
    "Or paste your syllabus content here",
    height=150,
    placeholder="Paste your units, topics and subtopics..."
)

col1, col2, col3 = st.columns(3)

with col1:
    exam_date = st.date_input(
        "Exam date",
        value=date.today() + timedelta(days=30),
        min_value=date.today() + timedelta(days=14),
        key="exam_date_input"
    )

with col2:
    daily_hours = st.number_input(
        "Available study hours per day",
        min_value=0.5,
        max_value=16.0,
        value=3.0,
        step=0.5,
        key="daily_hours_input"
    )

with col3:
    credit_weightage = st.number_input(
        "Subject credit weightage",
        min_value=0.5,
        max_value=10.0,
        value=1.0,
        step=0.5,
        key="credit_weightage_input"
    )


# ----------------------------------
# GENERATE STUDY PLAN
# ----------------------------------

if st.button(
    "Generate My Study Plan",
    type="primary",
    use_container_width=True
):

    try:

        syllabus_text = ""

        if pasted_text.strip():

            syllabus_text = pasted_text.strip()

        elif uploaded_file is not None:

            if uploaded_file.name.lower().endswith(".pdf"):

                syllabus_text = extract_text_from_pdf(
                    uploaded_file
                )

            elif uploaded_file.name.lower().endswith(".txt"):

                syllabus_text = extract_text_from_txt(
                    uploaded_file
                )

        else:

            st.error(
                "Please upload a syllabus or paste its content."
            )

        if syllabus_text:

            with st.spinner(
                "AI is analyzing your syllabus..."
            ):

                syllabus_data = analyze_syllabus(
                    syllabus_text
                )

            st.session_state.syllabus_data = syllabus_data

            # Save latest input values
            st.session_state.exam_date = exam_date
            st.session_state.daily_hours = daily_hours
            st.session_state.credit_weightage = credit_weightage

            with st.spinner(
                "Creating your personalized weekly roadmap..."
            ):

                study_plan = recalculate_study_plan(
                    syllabus_data=syllabus_data,
                    exam_date=exam_date,
                    daily_hours=daily_hours,
                    credit_weightage=credit_weightage
                )

            st.session_state.study_plan = study_plan

            st.success(
                "Your personalized study plan is ready!"
            )

    except Exception as error:

        st.error(
            f"Unable to generate study plan: {error}"
        )


# ----------------------------------
# DISPLAY SYLLABUS ANALYSIS
# ----------------------------------

if st.session_state.syllabus_data is not None:

    syllabus_data = st.session_state.syllabus_data

    st.divider()

    st.header("2. AI Syllabus Analysis")

    st.write(
        f"**Subject:** {syllabus_data.get('subject', 'Not identified')}"
    )

    units = syllabus_data.get("units", [])

    for unit in units:

        with st.expander(
            f"{unit.get('unit_name', 'Unit')} - "
            f"{unit.get('unit_title', '')}",
            expanded=True
        ):

            for topic in unit.get("topics", []):

                st.markdown(
                    f"**{topic.get('topic_name', 'Unnamed Topic')}**"
                )

                st.write(
                    f"Difficulty: {topic.get('difficulty', 'Medium')}"
                )

                st.write(
                    f"Estimated hours: "
                    f"{topic.get('estimated_hours', 0)}"
                )

                subtopics = topic.get("subtopics", [])

                if subtopics:

                    st.write("Subtopics:")

                    for subtopic in subtopics:
                        st.write(f"- {subtopic}")


# ----------------------------------
# DISPLAY WEEKLY STUDY PLAN
# ----------------------------------

if st.session_state.study_plan is not None:

    study_plan = st.session_state.study_plan

    st.divider()

    st.header("3. Your Weekly Study Roadmap")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Weeks",
        study_plan["total_weeks"]
    )

    col2.metric(
        "Required Study Hours",
        study_plan["total_required_hours"]
    )

    col3.metric(
        "Available Study Hours",
        study_plan["total_available_hours"]
    )

    if study_plan["is_overloaded"]:

        st.warning(
            "Your syllabus may require more hours than "
            "your available study time. Consider increasing "
            "daily study hours or extending your preparation period."
        )

        if study_plan.get("unscheduled_topics"):

            st.subheader(
                "Topics Requiring Additional Study Time"
            )

            for item in study_plan["unscheduled_topics"]:

                st.warning(
                    f"{item['unit']} - {item['topic']} "
                    f"({item['estimated_hours']} hours): "
                    f"{item['reason']}"
                )

    for week in study_plan["weeks"]:

        with st.expander(
            f"Week {week['week']} - {week['focus']}",
            expanded=True
        ):

            st.write(
                f"**Dates:** {week['start_date']} to "
                f"{week['end_date']}"
            )

            st.write(
                f"**Estimated hours:** {week['total_hours']}"
            )

            # ----------------------------------
            # DAILY STUDY SCHEDULE
            # ----------------------------------

            daily_schedule = week.get(
                "daily_schedule", []
            )

            if daily_schedule:

                st.markdown(
                    "### 📅 Daily Study Schedule"
                )

                for day in daily_schedule:

                    with st.container(border=True):

                        st.markdown(
                            f"**{day['date']}**"
                        )

                        st.caption(
                            f"Total study time: "
                            f"{day['total_hours']} hours"
                        )

                        for task in day["tasks"]:

                            st.write(
                                f"📘 {task['unit']} - "
                                f"{task['topic']} "
                                f"({task['hours']} hours)"
                            )

            # ----------------------------------
            # WEEKLY TOPIC DETAILS
            # ----------------------------------

            st.markdown(
                "### 📚 Weekly Topic Details"
            )

            for topic in week["topics"]:

                topic_name = topic["topic"]

                if topic_name.startswith("Revise all"):

                    st.markdown(
                        f"📖 **{topic_name}**"
                    )

                    st.write(
                        f"Estimated hours: "
                        f"{topic['estimated_hours']}"
                    )

                    continue

                if topic_name.startswith("Practice mock"):

                    st.markdown(
                        f"📝 **{topic_name}**"
                    )

                    st.write(
                        f"Estimated hours: "
                        f"{topic['estimated_hours']}"
                    )

                    continue

                st.markdown(
                    f"### {topic_name}"
                )

                st.write(
                    f"Unit: {topic.get('unit', 'General')}"
                )

                st.write(
                    f"Difficulty: "
                    f"{topic.get('difficulty', 'Medium')}"
                )

                st.write(
                    f"Estimated hours: "
                    f"{topic['estimated_hours']}"
                )

                # ----------------------------------
                # LEARNING RESOURCE LINKS
                # ----------------------------------

                queries = topic.get(
                    "resource_queries", []
                )

                if queries:

                    st.write(
                        "**Learning resources:**"
                    )

                    query = queries[0]

                    encoded_query = quote_plus(query)

                    st.markdown(
                        f"- [NPTEL search](https://www.google.com/search?q={encoded_query}+site%3Anptel.ac.in)"
                    )

                    st.markdown(
                        f"- [MIT OpenCourseWare search](https://www.google.com/search?q={encoded_query}+site%3Aocw.mit.edu)"
                    )

                    st.markdown(
                        f"- [YouTube search](https://www.youtube.com/results?search_query={encoded_query})"
                    )

                # ----------------------------------
                # TOPIC PROGRESS TRACKING
                # ----------------------------------

                progress_records = get_all_progress()

                saved_status = next(
                    (
                        item["status"]
                        for item in progress_records
                        if item["unit_name"] == topic.get("unit")
                        and item["topic_name"] == topic_name
                    ),
                    "Pending"
                )

                status_options = [
                    "Pending",
                    "Completed",
                    "Difficult"
                ]

                widget_key = (
                    f"status_{topic.get('unit')}_{topic_name}"
                )

                selected_status = st.selectbox(
                    f"Progress: {topic_name}",
                    status_options,
                    index=status_options.index(saved_status),
                    key=widget_key
                )

                if selected_status != saved_status:

                    if selected_status == "Completed":

                        mark_topic_completed(
                            topic.get("unit", "General"),
                            topic_name
                        )

                    elif selected_status == "Difficult":

                        mark_topic_difficult(
                            topic.get("unit", "General"),
                            topic_name
                        )

                    else:

                        mark_topic_pending(
                            topic.get("unit", "General"),
                            topic_name
                        )

                    st.rerun()

                st.divider()


    # ----------------------------------
    # PROGRESS DASHBOARD
    # ----------------------------------

    st.header(
        "4. Student Progress Dashboard"
    )

    summary = get_progress_summary(
        st.session_state.syllabus_data
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Tracked Topics",
        summary["total_tracked"]
    )

    col2.metric(
        "Completed",
        summary["completed"]
    )

    col3.metric(
        "Difficult",
        summary["difficult"]
    )

    col4.metric(
        "Pending",
        summary["pending"]
    )

    st.progress(
        summary["completion_percentage"] / 100
    )

    st.write(
        f"Overall completion: "
        f"{summary['completion_percentage']}%"
    )


    # ----------------------------------
    # DYNAMIC RECALIBRATION
    # ----------------------------------

    st.header(
        "5. Update Your Study Plan"
    )

    st.write(
        "When you complete topics or mark topics as difficult, "
        "recalculate your plan to redistribute the remaining workload."
    )

    if st.button(
        "Recalculate My Study Plan",
        type="primary",
        use_container_width=True
    ):

        try:

            # IMPORTANT:
            # Use the latest values from the input widgets.
            # Do not use previously saved session-state values.

            st.session_state.exam_date = exam_date

            st.session_state.daily_hours = daily_hours

            st.session_state.credit_weightage = credit_weightage

            with st.spinner(
                "Recalculating your study plan..."
            ):

                updated_plan = recalculate_study_plan(
                    syllabus_data=st.session_state.syllabus_data,
                    exam_date=exam_date,
                    daily_hours=daily_hours,
                    credit_weightage=credit_weightage
                )

            st.session_state.study_plan = updated_plan

            st.success(
                "Your study plan has been recalculated!"
            )

            st.rerun()

        except Exception as error:

            st.error(
                f"Could not update study plan: {error}"
            )


# ----------------------------------
# FOOTER
# ----------------------------------

st.divider()

st.caption(
    "Syllabus2Schedule AI | College Syllabus to "
    "Weekly Study Plan Agent"
)
