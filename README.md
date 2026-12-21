# SmartStudy AI Pro

A richer beginner-friendly capstone prototype aligned with **SDG 4 – Quality Education**.

## Features
- AI Study Buddy: TF-IDF + cosine similarity retrieval from a prepared learning knowledge base.
- Topic-wise Smart Quiz: beginner/intermediate difficulty, instant score and explanations.
- Notes Summarizer: extractive TF-IDF sentence ranking for pasted notes.
- Study Planner: creates a time-based plan and lets learners mark tasks complete.
- Progress Dashboard: stores quiz attempts and completed tasks locally; shows score history and CSV export.

## Setup on Windows
1. Extract the ZIP.
2. Open the `SmartStudy_AI_Pro` folder in VS Code.
3. In the terminal, run `python -m pip install -r requirements.txt`.
4. Run `python -m streamlit run app.py`.
5. Open the local address shown in the terminal (usually `http://localhost:8501`).

## Files
- `app.py`: Streamlit application
- `knowledge_base.json`: sample learning notes
- `requirements.txt`: Python dependencies
- `progress.json`: created automatically when the app saves progress

## Screenshots to capture
Capture Dashboard, AI Study Buddy result, Smart Quiz result, Notes Summarizer output, Study Planner and My Progress. Use actual screenshots from the running app.

## GitHub
Create a public repository named `SmartStudy-AI-Pro` and upload the project source files and final report. Add the public repository URL to the report.

## Technical honesty
This project uses information retrieval and extractive NLP summarization. It is not a general-purpose generative chatbot. The sample content is limited and should be expanded and reviewed before real educational use.
