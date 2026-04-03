import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

def get_generation_model():
    return genai.GenerativeModel('gemini-1.5-pro')

def generate_questions(exam: str, topic: str, count: int = 5):
    if not api_key or api_key == "your_gemini_api_key_here":
        raise ValueError("GEMINI_API_KEY not configured. Please set it in backend/.env")
    
    model = get_generation_model()
    prompt = f"""
    Generate {count} multiple-choice questions for the {exam} exam on the topic of {topic}.
    Ensure the questions are at the actual difficulty level of the {exam} exam, concept-based, and not vague.
    
    Respond STRICTLY with a valid JSON format having the following structure:
    {{
        "questions": [
            {{
                "id": "q1",
                "text": "Question text here?",
                "options": [
                    {{"id": "o1", "text": "Option A"}},
                    {{"id": "o2", "text": "Option B"}},
                    {{"id": "o3", "text": "Option C"}},
                    {{"id": "o4", "text": "Option D"}}
                ],
                "correct_option_id": "o2",
                "explanation": "Detailed explanation of why this option is correct."
            }}
        ]
    }}
    Do not include any formatting markdown like ```json.
    """
    
    response = model.generate_content(prompt)
    try:
        raw_text = response.text.strip()
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
            
        data = json.loads(raw_text)
        return data.get("questions", [])
    except Exception as e:
        print("Failed to parse Gemini response:", response.text)
        raise ValueError(f"Failed to generate questions. Gemini output parsing error: {e}")

def analyze_performance(submission: dict):
    if not api_key or api_key == "your_gemini_api_key_here":
        raise ValueError("GEMINI_API_KEY not configured. Please set it in backend/.env")
        
    model = get_generation_model()
    
    prompt = f"""
    A student has submitted a practice test for {submission.get('exam')} on the topic of {submission.get('topic')}.
    Here is the submission data in an evaluate structure:
    Overall Score: {submission.get('score')} / {submission.get('total')}
    Details:
    {json.dumps(submission.get('details'), indent=2)}
    
    Provide a performance analysis containing the weak sub-topics, strong sub-topics, and personalized improvement suggestions.
    
    Respond STRICTLY with a valid JSON format:
    {{
        "weak_topics": ["sub-topic 1", "sub-topic 2"],
        "strong_topics": ["sub-topic 3"],
        "improvement_suggestions": "Detailed personalized suggestions here."
    }}
    Do not include any formatting markdown like ```json.
    """
    
    response = model.generate_content(prompt)
    try:
        raw_text = response.text.strip()
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
            
        data = json.loads(raw_text)
        return data
    except Exception as e:
        print("Failed to parse Gemini analysis response:", response.text)
        raise ValueError(f"Failed to generate analysis. Gemini output parsing error: {e}")
