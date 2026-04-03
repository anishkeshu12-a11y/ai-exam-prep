from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import TestGenerationResponse, TestSubmission, PerformanceAnalysis, Question
from ai_service import generate_questions, analyze_performance

app = FastAPI(title="AI Exam Prep API")

# Add CORS middleware to allow Streamlit frontend to make requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/generate/{exam}/{topic}", response_model=TestGenerationResponse)
def get_questions(exam: str, topic: str):
    try:
        questions_data = generate_questions(exam, topic, count=5)
        # Convert dictionary data to Pydantic objects for validation
        validated_questions = [Question(**q) for q in questions_data]
        return TestGenerationResponse(
            exam=exam,
            topic=topic,
            questions=validated_questions
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/submit-test", response_model=PerformanceAnalysis)
def submit_test(submission: TestSubmission):
    try:
        score = 0
        details = []
        
        # Calculate score locally
        questions_dict = {q.id: q for q in submission.questions}
        for ans in submission.answers:
            q = questions_dict.get(ans.question_id)
            if q:
                is_correct = ans.selected_option_id == q.correct_option_id
                if is_correct:
                    score += 1
                details.append({
                    "question_text": q.text,
                    "student_answer_id": ans.selected_option_id,
                    "correct_answer_id": q.correct_option_id,
                    "is_correct": is_correct,
                    "explanation": q.explanation
                })
        
        total = len(submission.questions)
        
        # Request detailed analysis from AI
        analysis_data = analyze_performance({
            "exam": submission.exam,
            "topic": submission.topic,
            "score": score,
            "total": total,
            "details": details
        })
        
        return PerformanceAnalysis(
            score=score,
            total=total,
            weak_topics=analysis_data.get("weak_topics", []),
            strong_topics=analysis_data.get("strong_topics", []),
            improvement_suggestions=analysis_data.get("improvement_suggestions", "Keep practicing to improve your score.")
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
