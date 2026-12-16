from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.schemas import StartRequest, EvaluateRequest, FinishRequest
from app.ai import generate_question, evaluate_answer, final_report

load_dotenv()
app = FastAPI(title="AI InterviewPro", version="1.0.0")
BASE = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

@app.get("/")
async def home():
    return FileResponse(BASE / "static" / "index.html")

@app.get("/health")
async def health():
    return {"status":"ok","service":"AI InterviewPro"}

@app.post("/api/interview/start")
async def start(req: StartRequest):
    try: return {"question_number":1,"total_questions":5,**(await generate_question(req,1))}
    except Exception as e: raise HTTPException(502, f"Question generation failed: {e}")

@app.post("/api/interview/question")
async def question(req: StartRequest, question_number: int = 2):
    if question_number < 1 or question_number > 10: raise HTTPException(400,"Invalid question number")
    try: return {"question_number":question_number,"total_questions":5,**(await generate_question(req,question_number))}
    except Exception as e: raise HTTPException(502, f"Question generation failed: {e}")

@app.post("/api/interview/evaluate")
async def evaluate(req: EvaluateRequest):
    try: return await evaluate_answer(req)
    except Exception as e: raise HTTPException(502, f"Evaluation failed: {e}")

@app.post("/api/interview/finish")
async def finish(req: FinishRequest):
    return await final_report(req.domain,req.experience,req.evaluations)
