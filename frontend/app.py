import streamlit as st
import requests

# Constants
API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="AI Exam Prep", page_icon="🎓", layout="centered")

# Initialize session state
if "view" not in st.session_state:
    st.session_state.view = "home"
if "questions" not in st.session_state:
    st.session_state.questions = []
if "exam" not in st.session_state:
    st.session_state.exam = ""
if "topic" not in st.session_state:
    st.session_state.topic = ""
if "user_answers" not in st.session_state:
    st.session_state.user_answers = {}
if "results" not in st.session_state:
    st.session_state.results = None

def generate_questions(exam, topic):
    with st.spinner("Generating questions using AI... Please wait."):
        try:
            response = requests.get(f"{API_URL}/generate/{exam}/{topic}")
            if response.status_code == 200:
                data = response.json()
                st.session_state.questions = data['questions']
                st.session_state.exam = data['exam']
                st.session_state.topic = data['topic']
                st.session_state.user_answers = {}
                st.session_state.view = "test"
                st.rerun()
            else:
                st.error(f"Error generating questions: {response.text}")
        except Exception as e:
            st.error(f"Could not connect to Backend: {e}")

def evaluate_test():
    with st.spinner("AI is analyzing your performance..."):
        answers = []
        for q_id, opt_id in st.session_state.user_answers.items():
            answers.append({
                "question_id": q_id,
                "selected_option_id": opt_id
            })
            
        payload = {
            "exam": st.session_state.exam,
            "topic": st.session_state.topic,
            "questions": st.session_state.questions,
            "answers": answers
        }
        
        try:
            response = requests.post(f"{API_URL}/submit-test", json=payload)
            if response.status_code == 200:
                st.session_state.results = response.json()
                st.session_state.view = "results"
                st.rerun()
            else:
                st.error(f"Error analyzing test: {response.text}")
        except Exception as e:
            st.error(f"Could not connect to Backend: {e}")

def go_home():
    st.session_state.view = "home"
    st.session_state.questions = []
    st.session_state.user_answers = {}
    st.session_state.results = None
    st.rerun()

# Router
if st.session_state.view == "home":
    st.title("🎓 AI-Powered Exam Prep")
    st.markdown("Generate dynamic multiple-choice questions for **GATE** and **CAT** using AI.")
    
    st.subheader("Select Parameters")
    exam_option = st.selectbox("Select Exam", ["GATE", "CAT"])
    topic_input = st.text_input("Enter Topic (e.g., Operating Systems, Probability, Data Structures)", placeholder="Type a topic...")
    
    if st.button("Generate Practice Test", type="primary"):
        if exam_option and topic_input:
            generate_questions(exam_option, topic_input)
        else:
            st.warning("Please provide a topic.")

elif st.session_state.view == "test":
    st.title("📝 Practice Test")
    st.markdown(f"**Exam:** {st.session_state.exam} | **Topic:** {st.session_state.topic}")
    
    with st.form("exam_form"):
        for i, q in enumerate(st.session_state.questions):
            st.markdown(f"### Q{i+1}: {q['text']}")
            
            options_dict = {opt['id']: opt['text'] for opt in q['options']}
            
            selected = st.radio(
                "Select your answer",
                options=list(options_dict.keys()),
                format_func=lambda x: options_dict.get(x, x),
                key=f"q_{q['id']}",
                index=None
            )
            
            if selected:
                st.session_state.user_answers[q['id']] = selected
                
        submit_button = st.form_submit_button("Submit Test for Analysis", type="primary")
        
        if submit_button:
            if len(st.session_state.user_answers) < len(st.session_state.questions):
                st.warning("Please answer all questions before submitting.")
            else:
                evaluate_test()
                
    if st.button("Cancel & Go Back"):
        go_home()

elif st.session_state.view == "results":
    res = st.session_state.results
    
    st.title("📊 Performance Analysis")
    st.header(f"Your Score: {res.get('score', 0)} / {res.get('total', 0)}")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🟢 Strong Topics")
        for st_topic in res.get('strong_topics', []):
            st.markdown(f"- {st_topic}")
            
    with col2:
        st.subheader("🔴 Weak Topics")
        for wk_topic in res.get('weak_topics', []):
            st.markdown(f"- {wk_topic}")
            
    st.subheader("💡 Improvement Suggestions")
    st.markdown(res.get('improvement_suggestions', ''))
    
    st.divider()
    st.subheader("Answer Key & Explanations")
    for i, q in enumerate(st.session_state.questions):
        st.markdown(f"**Q{i+1}: {q['text']}**")
        student_ans = st.session_state.user_answers.get(q['id'])
        
        student_ans_text = next((opt['text'] for opt in q['options'] if opt['id'] == student_ans), "None")
        correct_ans_text = next((opt['text'] for opt in q['options'] if opt['id'] == q['correct_option_id']), "None")
        
        if student_ans == q['correct_option_id']:
            st.success(f"Your Answer: **{student_ans_text}** (Correct)")
        else:
            st.error(f"Your Answer: **{student_ans_text}** (Incorrect)")
            st.info(f"Correct Answer: **{correct_ans_text}**")
            
        st.markdown(f"*{q['explanation']}*")
        st.markdown("---")
        
    st.button("Take Another Test", on_click=go_home, type="primary")
