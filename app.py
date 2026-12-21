import json
import re
from pathlib import Path
from datetime import date, datetime

import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(page_title="SmartStudy AI Pro", page_icon="🎓", layout="wide")

ROOT = Path(__file__).parent
KB_FILE = ROOT / "knowledge_base.json"
PROGRESS_FILE = ROOT / "progress.json"

with open(KB_FILE, "r", encoding="utf-8") as f:
    KNOWLEDGE = json.load(f)

def load_progress():
    if PROGRESS_FILE.exists():
        try:
            return json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"quiz_attempts": [], "completed_tasks": [], "goals": [], "notes_summaries": 0}

def save_progress(data):
    PROGRESS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")

progress = load_progress()

QUIZ = [
    {"topic":"Python","level":"Beginner","q":"Which symbol is used for comments in Python?","options":["//","#","<!--","**"],"answer":"#","why":"A single-line Python comment begins with #."},
    {"topic":"Python","level":"Beginner","q":"Which data type stores True or False?","options":["String","Boolean","List","Float"],"answer":"Boolean","why":"The bool type stores True or False values."},
    {"topic":"Python","level":"Intermediate","q":"What does len([4, 8, 2]) return?","options":["2","3","4","14"],"answer":"3","why":"There are three items in the list."},
    {"topic":"SQL","level":"Beginner","q":"Which SQL command retrieves data?","options":["SELECT","UPDATE","DROP","INSERT"],"answer":"SELECT","why":"SELECT is used to retrieve rows from a table."},
    {"topic":"SQL","level":"Beginner","q":"Which clause filters rows in SQL?","options":["ORDER BY","WHERE","GROUP BY","JOIN"],"answer":"WHERE","why":"WHERE applies a condition to filter rows."},
    {"topic":"SQL","level":"Intermediate","q":"Which function counts rows?","options":["SUM()","AVG()","COUNT()","ROUND()"],"answer":"COUNT()","why":"COUNT() returns the number of rows or non-null values, depending on its use."},
    {"topic":"Excel","level":"Beginner","q":"Which formula adds values in cells A1 to A5?","options":["=ADD(A1:A5)","=SUM(A1:A5)","=TOTAL(A1:A5)","=COUNT(A1:A5)"],"answer":"=SUM(A1:A5)","why":"SUM adds numbers in the selected range."},
    {"topic":"Excel","level":"Beginner","q":"Which function finds the average?","options":["MIN","MAX","AVERAGE","COUNT"],"answer":"AVERAGE","why":"AVERAGE calculates the arithmetic mean."},
    {"topic":"Excel","level":"Intermediate","q":"Which reference stays fixed when copied?","options":["A1","$A$1","A$1:B2","A:A"],"answer":"$A$1","why":"An absolute reference uses $ before the column and row."},
    {"topic":"Data Science","level":"Beginner","q":"What is the first major step in a data science project?","options":["Deploy model","Understand the problem","Delete data","Make a chart"],"answer":"Understand the problem","why":"A clear problem definition guides data collection and analysis."},
    {"topic":"Data Science","level":"Beginner","q":"What is data cleaning?","options":["Removing a dataset","Fixing missing or incorrect data","Drawing charts","Encrypting data"],"answer":"Fixing missing or incorrect data","why":"Data cleaning improves data quality before analysis."},
    {"topic":"Data Science","level":"Intermediate","q":"Which measure is less affected by extreme values?","options":["Mean","Median","Range","Sum"],"answer":"Median","why":"The median is based on the middle ordered value."},
    {"topic":"AI & ML","level":"Beginner","q":"What does AI stand for?","options":["Automated Internet","Artificial Intelligence","Advanced Input","Applied Integration"],"answer":"Artificial Intelligence","why":"AI refers to computer systems performing tasks associated with human intelligence."},
    {"topic":"AI & ML","level":"Intermediate","q":"What is supervised learning trained with?","options":["Only images","Labeled examples","No data","Random guesses"],"answer":"Labeled examples","why":"Supervised learning uses examples paired with known target labels."},
    {"topic":"AI & ML","level":"Intermediate","q":"What is overfitting?","options":["Model performs well on new data","Model memorizes training data and generalizes poorly","Dataset is too small to open","Model has no parameters"],"answer":"Model memorizes training data and generalizes poorly","why":"An overfit model captures noise in training data and performs poorly on unseen data."}
]

# Build an offline text retrieval index.
kb_texts = [x["content"] for x in KNOWLEDGE]
vectorizer = TfidfVectorizer(stop_words="english")
kb_matrix = vectorizer.fit_transform(kb_texts)

def summarize_text(text, count=4):
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text.strip()) if len(s.strip()) > 20]
    if not sentences:
        return []
    if len(sentences) <= count:
        return sentences
    vec = TfidfVectorizer(stop_words="english")
    matrix = vec.fit_transform(sentences)
    scores = matrix.sum(axis=1).A1
    chosen = sorted(scores.argsort()[-count:])
    return [sentences[i] for i in chosen]

st.sidebar.title("🎓 SmartStudy AI Pro")
st.sidebar.caption("Personal learning companion | SDG 4")
student = st.sidebar.text_input("Learner name", value=st.session_state.get("student_name", "Student"))
st.session_state["student_name"] = student
page = st.sidebar.radio("Navigate", [
    "🏠 Dashboard", "🤖 AI Study Buddy", "📝 Smart Quiz",
    "🧠 Notes Summarizer", "📅 Study Planner", "📈 My Progress", "ℹ️ About"
])
st.sidebar.divider()
st.sidebar.caption("Works locally. Your progress is saved in progress.json on this computer.")

st.title("🎓 SmartStudy AI Pro")
st.caption("Learn smarter. Practise regularly. Track your progress.")
st.info("An AI-assisted learning prototype aligned with **SDG 4 – Quality Education**.")

if page == "🏠 Dashboard":
    attempts = progress["quiz_attempts"]
    avg = round(sum(a["percentage"] for a in attempts) / len(attempts), 1) if attempts else 0
    done = len(progress["completed_tasks"])
    goals = len(progress["goals"])
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Learning topics", len(KNOWLEDGE))
    c2.metric("Quiz attempts", len(attempts))
    c3.metric("Average quiz score", f"{avg}%")
    c4.metric("Completed study tasks", done)
    st.subheader(f"Welcome, {student}!")
    left,right = st.columns(2)
    with left:
        st.markdown("### Your learning tools")
        st.markdown("- **AI Study Buddy:** finds relevant explanations from the built-in knowledge base.")
        st.markdown("- **Smart Quiz:** topic-wise questions at beginner and intermediate levels, with explanations.")
        st.markdown("- **Notes Summarizer:** extracts key sentences from notes you paste.")
        st.markdown("- **Study Planner:** creates a daily plan and lets you mark tasks complete.")
        st.markdown("- **My Progress:** tracks quiz results and completed tasks.")
    with right:
        st.markdown("### Quick start")
        st.write("1. Choose a topic in AI Study Buddy.")
        st.write("2. Attempt a short quiz.")
        st.write("3. Create a study plan for today.")
        st.write("4. Review your progress at the end of the session.")
        st.success("Small daily practice builds long-term learning habits.")
    if attempts:
        st.markdown("### Recent quiz activity")
        st.dataframe(pd.DataFrame(attempts[-5:][::-1]), use_container_width=True, hide_index=True)

elif page == "🤖 AI Study Buddy":
    st.subheader("Ask a question about a learning topic")
    st.write("Enter a question in your own words. The system searches prepared learning notes and returns the closest match.")
    q = st.text_input("Your question", placeholder="Example: Explain SQL WHERE clause")
    if st.button("Find the best explanation", type="primary"):
        if not q.strip():
            st.warning("Please type a question.")
        else:
            qv = vectorizer.transform([q])
            scores = cosine_similarity(qv, kb_matrix).flatten()
            idx = int(scores.argmax())
            if scores[idx] < 0.06:
                st.warning("No close match found. Try Python, SQL, Excel, Data Science, or AI & ML.")
            else:
                item = KNOWLEDGE[idx]
                st.success(f"Best match: {item['topic']} | Match score: {scores[idx]:.2f}")
                st.markdown(item["content"])
                st.caption("The match score indicates text similarity, not factual correctness. This feature retrieves prepared notes; it does not generate unrestricted answers.")
    st.markdown("**Try:** What is data cleaning? | How does SQL SELECT work? | What is a Python list?")

elif page == "📝 Smart Quiz":
    st.subheader("Topic-wise practice quiz")
    topics = sorted(set(x["topic"] for x in QUIZ))
    topic = st.selectbox("Choose a topic", topics)
    level = st.selectbox("Choose difficulty", ["Beginner", "Intermediate", "All levels"])
    pool = [x for x in QUIZ if x["topic"] == topic and (level == "All levels" or x["level"] == level)]
    if not pool:
        st.warning("No questions for this selection.")
    else:
        count = min(5, len(pool))
        selected = pool[:count]
        with st.form("smart_quiz"):
            answers = []
            for i,item in enumerate(selected):
                st.markdown(f"**Q{i+1}. {item['q']}**")
                answers.append(st.radio("Choose one answer", item["options"], key=f"quiz_{topic}_{level}_{i}", label_visibility="collapsed"))
            submitted = st.form_submit_button("Check my answers", type="primary")
        if submitted:
            score = sum(a == item["answer"] for a,item in zip(answers,selected))
            pct = round(score / len(selected) * 100)
            progress["quiz_attempts"].append({
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "topic": topic, "level": level, "score": score,
                "total": len(selected), "percentage": pct
            })
            save_progress(progress)
            st.metric("Your result", f"{score}/{len(selected)}", f"{pct}%")
            for i,(a,item) in enumerate(zip(answers,selected),1):
                if a == item["answer"]:
                    st.success(f"Q{i}: Correct. {item['why']}")
                else:
                    st.error(f"Q{i}: Correct answer: {item['answer']}. {item['why']}")
            st.info("Your result has been saved in My Progress.")

elif page == "🧠 Notes Summarizer":
    st.subheader("Turn long notes into key points")
    st.write("Paste your own study notes below. SmartStudy uses TF-IDF sentence scoring to select important sentences.")
    raw = st.text_area("Paste notes here", height=240, placeholder="Paste a paragraph or your class notes...")
    n = st.slider("Number of key points", 2, 8, 4)
    if st.button("Summarize my notes", type="primary"):
        if len(raw.strip()) < 40:
            st.warning("Please paste a little more text (at least 40 characters).")
        else:
            points = summarize_text(raw, n)
            if points:
                st.markdown("### Key points")
                for point in points:
                    st.markdown(f"- {point}")
                progress["notes_summaries"] = progress.get("notes_summaries", 0) + 1
                save_progress(progress)
                st.success("Summary created. This is an extractive summary, so it selects sentences from your original notes.")
            else:
                st.warning("Could not find clear sentences. Add full sentences and try again.")

elif page == "📅 Study Planner":
    st.subheader("Create a practical study plan")
    with st.form("planner"):
        subject = st.text_input("Subject / topic", placeholder="Example: SQL basics")
        total = st.slider("Available study time (minutes)", 30, 240, 60, step=15)
        study_date = st.date_input("Study date", value=date.today())
        submitted = st.form_submit_button("Generate study plan", type="primary")
    if submitted:
        if not subject.strip():
            st.warning("Enter a subject first.")
        else:
            blocks = [
                ("Understand concepts", round(total*0.40), "Read notes and understand the main ideas."),
                ("Practise", round(total*0.40), "Solve examples or attempt practice questions."),
                ("Revise", total-round(total*0.40)-round(total*0.40), "Recall key points without looking at notes.")
            ]
            st.markdown(f"### Plan for {subject} — {study_date}")
            for i,(name,mins,desc) in enumerate(blocks):
                st.write(f"**{i+1}. {name} — {mins} minutes**")
                st.caption(desc)
                key = f"{study_date}|{subject}|{name}"
                checked = key in progress["completed_tasks"]
                if st.checkbox("Mark as completed", value=checked, key=f"task_{key}"):
                    if key not in progress["completed_tasks"]:
                        progress["completed_tasks"].append(key)
                elif key in progress["completed_tasks"]:
                    progress["completed_tasks"].remove(key)
            save_progress(progress)
            st.success("Your plan is saved locally. Mark each task as completed as you finish it.")

elif page == "📈 My Progress":
    st.subheader("Your learning progress")
    attempts = progress["quiz_attempts"]
    c1,c2,c3 = st.columns(3)
    c1.metric("Quiz attempts", len(attempts))
    avg = round(sum(a["percentage"] for a in attempts)/len(attempts),1) if attempts else 0
    c2.metric("Average score", f"{avg}%")
    c3.metric("Notes summarized", progress.get("notes_summaries",0))
    st.metric("Study tasks completed", len(progress["completed_tasks"]))
    if attempts:
        df = pd.DataFrame(attempts)
        st.markdown("### Quiz score history")
        st.line_chart(df.set_index("date")["percentage"])
        st.markdown("### Attempt details")
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button("Download my quiz history (CSV)", df.to_csv(index=False).encode("utf-8"), "smartstudy_quiz_history.csv", "text/csv")
    else:
        st.info("No quiz attempts yet. Complete a quiz to start tracking your progress.")
    if progress["completed_tasks"]:
        st.markdown("### Completed study tasks")
        for task in progress["completed_tasks"]:
            st.write("✅ " + task.replace("|", " — "))

else:
    st.subheader("About this capstone project")
    st.markdown("""
**Project:** SmartStudy AI Pro  
**Selected SDG:** SDG 4 – Quality Education

**Problem addressed:** Students may struggle to find simple explanations, practise consistently, summarize study notes and organize their learning time.

**AI / NLP methods used:**
- TF-IDF and cosine similarity for matching questions with relevant learning notes.
- TF-IDF sentence scoring for extractive note summarization.

**Other application functions:** Topic-wise quizzes, answer explanations, study planning, local progress tracking and CSV export.

**Limitations:** The built-in knowledge base and quiz bank are small examples. The question matcher retrieves existing notes and does not create new factual answers. The summarizer selects original sentences and may miss context. Progress is stored locally in a JSON file on this computer.

**Future scope:** Add more verified learning content, Marathi/Hindi support, teacher-reviewed quizzes, secure student accounts, cloud synchronization, accessibility options and carefully evaluated generative AI.
""")
    st.caption("This is an educational prototype, not a replacement for teachers or verified textbooks.")
