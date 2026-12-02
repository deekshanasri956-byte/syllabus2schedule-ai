# Syllabus2Schedule AI – College Syllabus to Weekly Study Plan Agent

An AI-powered study planning assistant that converts a college syllabus into a personalized weekly study roadmap. It helps students organize their preparation based on their syllabus, exam date, available study hours, and topic difficulty.

## 🚀 Live Demo

**Live Application:** https://syllabus2schedule-ai-wyujgvvuxmqevy2cvkczh9.streamlit.app/

**GitHub Repository:** https://github.com/deekshanasri956-byte/syllabus2schedule-ai

## 🎯 Problem Statement

Students often find it difficult to plan their exam preparation because syllabuses contain multiple units, topics, and subtopics. Manually dividing these topics into a realistic study schedule can be time-consuming.

Syllabus2Schedule AI solves this problem by analyzing the syllabus and automatically generating a structured study plan.

## ✨ Features

- **Syllabus Upload:** Upload a PDF or TXT syllabus, or paste syllabus content.
- **AI-Powered Analysis:** Uses Google Gemini to identify subjects, units, topics, subtopics, difficulty levels, and estimated study hours.
- **Personalized Study Plan:** Generates a weekly roadmap based on the exam date and daily study hours.
- **Smart Time Allocation:** Estimates topic study hours using difficulty levels and credit weightage.
- **Revision Planning:** Reserves the final seven days before the exam for revision and mock tests.
- **Learning Resources:** Provides resource links to NPTEL, MIT OpenCourseWare, and YouTube.
- **Progress Tracking:** Track each topic as Pending, Completed, or Difficult.
- **Dynamic Recalculation:** Updates the study plan based on completed and difficult topics.
- **Overload Detection:** Warns students when the available study time is insufficient.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | User interface |
| Google Gemini API | Syllabus analysis |
| PDFPlumber | PDF text extraction |
| SQLite | Progress data storage |
| Pandas | Data handling |
| Python-dotenv | Environment variable management |

## 🏗️ Project Architecture

1. **Input Layer:** Accepts syllabus PDF, TXT, or pasted text, exam date, and daily study hours.
2. **Syllabus Parser:** Extracts text from uploaded documents.
3. **AI Analysis:** Gemini identifies the syllabus structure and estimates topic difficulty and study hours.
4. **Planning Engine:** Distributes topics across available weeks and reserves time for revision.
5. **Progress Management:** Stores topic status in SQLite.
6. **Dynamic Recalculation:** Regenerates the roadmap using the latest progress.
7. **Output Layer:** Displays weekly plans, daily schedules, resource links, and progress statistics.

## 📂 Project Structure

```text
syllabus2schedule-ai/
│
├── app.py              # Streamlit application
├── syllabus_parser.py  # PDF and TXT syllabus extraction
├── ai_agent.py         # Gemini-powered syllabus analysis
├── planner.py          # Study plan generation logic
├── progress.py         # Progress tracking and recalculation
├── database.py         # SQLite database operations
├── requirements.txt    # Project dependencies
├── .gitignore          # Files excluded from Git
└── README.md           # Project documentation
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/deekshanasri956-byte/syllabus2schedule-ai.git
cd syllabus2schedule-ai
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Gemini API key

Create a `.env` file in the project folder:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Keep your API key private. Never upload the `.env` file to GitHub.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🧪 Testing and Validation

The application was tested with the following scenarios:

- Uploading a syllabus PDF and generating a study plan.
- Extracting units, topics, and subtopics using AI.
- Generating weekly and daily schedules.
- Tracking completed and difficult topics.
- Verifying that completed topics are excluded after recalculation.
- Checking that difficult topics receive additional study time.
- Testing insufficient study hours and overload warnings.
- Verifying learning resource links.
- Testing the deployed application.

## 🛡️ Failure Handling

- Invalid or empty syllabus input is handled with validation messages.
- PDFs without extractable text require the user to provide text-based content.
- Missing Gemini API configuration produces a clear error message.
- Insufficient study time is identified through overload warnings.
- Progress information is stored in SQLite so it can be used during recalculation.

## 🔮 Future Improvements

- Support for image-based syllabus files using OCR.
- More personalized learning resource recommendations.
- Calendar integration and study reminders.
- Improved schedule optimization based on student learning patterns.

## 👩‍💻 Developed By

**Deekshana Sri R**

College Syllabus to Weekly Study Plan Agent

Built using Python, Streamlit, Google Gemini API, and SQLite.
