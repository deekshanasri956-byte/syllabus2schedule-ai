
import streamlit as st
import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()


def analyze_syllabus(syllabus_text):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets["GEMINI_API_KEY"]
        except Exception:
            api_key = None

    if not api_key:
        raise ValueError(
            "Gemini API key not found. "
            "Please configure GEMINI_API_KEY in Streamlit Secrets."
        )

    if not syllabus_text or not syllabus_text.strip():
        raise ValueError("Please provide syllabus text.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an expert college academic syllabus analyzer.

Analyze the syllabus below carefully.

Extract:
1. Subject name.
2. All units and their titles.
3. Topics and subtopics.
4. Difficulty: Easy, Medium, or Hard.
5. Estimated study hours for each topic.
6. Free learning resource search queries.

Rules:
- Preserve the original syllabus content.
- Do not invent topics or subtopics.
- Estimate hours based on topic complexity.
- Return only valid JSON.
- Use the exact structure below.

{{
    "subject": "Subject name",
    "units": [
        {{
            "unit_name": "Unit 1",
            "unit_title": "Unit title",
            "topics": [
                {{
                    "topic_name": "Topic name",
                    "subtopics": ["Subtopic 1", "Subtopic 2"],
                    "difficulty": "Medium",
                    "estimated_hours": 2,
                    "resource_queries": [
                        "NPTEL topic name",
                        "YouTube topic name"
                    ]
                }}
            ]
        }}
    ]
}}

SYLLABUS:
{syllabus_text}
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "system_instruction": (
                    "You are an accurate academic syllabus analyzer. "
                    "Return valid JSON without markdown."
                )
            }
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        result = json.loads(response.text)

        if not isinstance(result.get("units"), list):
            raise ValueError("AI returned an invalid syllabus structure.")

        if not result["units"]:
            raise ValueError("No syllabus units were identified.")

        return result

    except json.JSONDecodeError:
        raise ValueError("Gemini returned invalid JSON. Please try again.")

    except ValueError:
        raise

    except Exception as error:
        raise RuntimeError(
            f"Gemini syllabus analysis failed: {error}"
        )
