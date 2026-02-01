import base64
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import List
import os

app = FastAPI(title="UoH GPA & CGPA Calculator API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static folder
app.mount("/static", StaticFiles(directory="static"), name="static")

# -------------------- Data Models --------------------
class Subject(BaseModel):
    marks: float = Field(..., ge=0, le=100)
    credit_hours: float = Field(..., gt=0)

class GPARequest(BaseModel):
    subjects: List[Subject]

class GPAResponse(BaseModel):
    gpa: float

class Semester(BaseModel):
    gpa: float = Field(..., ge=0, le=4)
    credit_hours: float = Field(..., gt=0)

class CGPARequest(BaseModel):
    semesters: List[Semester]

class CGPAResponse(BaseModel):
    cgpa: float

# -------------------- GPA / CGPA Logic --------------------
def convert_marks_to_gpa(marks: float) -> float:
    if marks >= 85: return 4.0
    if marks >= 80: return 3.5 + (marks - 80) * 0.1
    if marks >= 75: return 3.0 + (marks - 75) * 0.1
    if marks >= 70: return 2.5 + (marks - 70) * 0.1
    if marks >= 65: return 2.0 + (marks - 65) * 0.1
    if marks >= 60: return 1.5 + (marks - 60) * 0.1
    if marks >= 50: return 1.0 + (marks - 50) * 0.05
    return 0.0

def calculate_gpa(subjects: List[Subject]) -> float:
    total_quality_points = sum(convert_marks_to_gpa(s.marks) * s.credit_hours for s in subjects)
    total_credit_hours = sum(s.credit_hours for s in subjects)
    return round(total_quality_points / total_credit_hours, 2) if total_credit_hours else 0.0

def calculate_cgpa(semesters: List[Semester]) -> float:
    total_points = sum(s.gpa * s.credit_hours for s in semesters)
    total_credits = sum(s.credit_hours for s in semesters)
    return round(total_points / total_credits, 2) if total_credits else 0.0

# -------------------- API Endpoints --------------------
@app.post("/calculate-gpa", response_model=GPAResponse)
def gpa_calculator(request: GPARequest):
    return {"gpa": calculate_gpa(request.subjects)}

@app.post("/calculate-cgpa", response_model=CGPAResponse)
def cgpa_calculator(request: CGPARequest):
    return {"cgpa": calculate_cgpa(request.semesters)}

# -------------------- Logo Endpoint --------------------
with open("logo.png.jpg", "rb") as f:
    encoded_logo = base64.b64encode(f.read()).decode("utf-8")

@app.get("/logo")
def get_logo():
    return {"logo": f"data:image/png;base64,{encoded_logo}"}

# -------------------- Serve Frontend --------------------
@app.get("/", response_class=FileResponse)
def root():
    return "static/index.html"  # <-- this now sends the actual HTML file

# -------------------- Run --------------------
if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 5000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)