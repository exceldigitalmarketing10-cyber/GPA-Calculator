import base64
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List

# ---------------------------------------------
# FASTAPI APP
# ---------------------------------------------
app = FastAPI(
    title="UoH GPA & CGPA Calculator API",
    description="Professional API for GPA and CGPA Calculation",
    version="2.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------
# DATA MODELS
# ---------------------------------------------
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

# ---------------------------------------------
# GPA CALCULATION LOGIC
# ---------------------------------------------
def convert_marks_to_gpa(marks: float) -> float:
    if marks >= 85:
        return 4.0
    if marks >= 80:
        return 3.5 + (marks - 80) * 0.1
    if marks >= 75:
        return 3.0 + (marks - 75) * 0.1
    if marks >= 70:
        return 2.5 + (marks - 70) * 0.1
    if marks >= 65:
        return 2.0 + (marks - 65) * 0.1
    if marks >= 60:
        return 1.5 + (marks - 60) * 0.1
    if marks >= 50:
        return 1.0 + (marks - 50) * 0.05
    return 0.0

def calculate_gpa(subjects: List[Subject]) -> float:
    total_quality_points = 0
    total_credit_hours = 0
    for sub in subjects:
        gpa = convert_marks_to_gpa(sub.marks)
        total_quality_points += gpa * sub.credit_hours
        total_credit_hours += sub.credit_hours
    if total_credit_hours == 0:
        return 0.0
    return round(total_quality_points / total_credit_hours, 2)

def calculate_cgpa(semesters: List[Semester]) -> float:
    total_points = 0
    total_credits = 0
    for sem in semesters:
        total_points += sem.gpa * sem.credit_hours
        total_credits += sem.credit_hours
    if total_credits == 0:
        return 0.0
    return round(total_points / total_credits, 2)

# ---------------------------------------------
# API ENDPOINTS
# ---------------------------------------------
@app.post("/calculate-gpa", response_model=GPAResponse)
def gpa_calculator(request: GPARequest):
    gpa = calculate_gpa(request.subjects)
    return {"gpa": gpa}

@app.post("/calculate-cgpa", response_model=CGPAResponse)
def cgpa_calculator(request: CGPARequest):
    cgpa = calculate_cgpa(request.semesters)
    return {"cgpa": cgpa}

# ---------------------------------------------
# University Logo Endpoint
# ---------------------------------------------
# Updated file name: logo.png.jpg
with open("logo.png.jpg", "rb") as image_file:
    encoded_logo = base64.b64encode(image_file.read()).decode("utf-8")

@app.get("/logo")
def get_logo():
    return {"logo": f"data:image/png;base64,{encoded_logo}"}

# ---------------------------------------------
# ROOT TEST ENDPOINT
# ---------------------------------------------
@app.get("/")
def home():
    return {"message": "GPA & CGPA Calculator API is Running Successfully"}
