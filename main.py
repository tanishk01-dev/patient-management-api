
# from fastapi import FastAPI
# from pydantic import BaseModel

# app = FastAPI()

# employees = [
#     {
#         "id": 4,
#         "name": "Tanishk",
#         "department": "Software Engineering",
#         "salary": 75000,
#     }
# ]

# class Employee(BaseModel):
#     id: int
#     name: str
#     department: str
#     salary: float

# @app.post("/employees")
# def create_employee(employee: Employee):
#     employees.append(employee.model_dump())

#     return {
#         "message": "Employee created successfully",
#         "employee": employee,
#     }
 

from fastapi import FastAPI
from typing import Optional, Literal
from fastapi import Query, HTTPException, Path
from pydantic import BaseModel, Field, computed_field
import json
app = FastAPI()

def load_data():
    with open("patients.json", "r") as p:
        data = json.load(p)
    # Load data from a file or database
    return data

def save_data(data):
    # Write the whole dict back to the file (indent=2 keeps it readable)
    with open("patients.json", "w") as p:
        json.dump(data, p, indent=2)


# ---------- Pydantic models ----------

class Patient(BaseModel):
    """Everything needed to CREATE a patient. bmi and verdict are calculated, not sent."""
    id: str = Field(..., description="Patient id", examples=["P006"])
    name: str = Field(..., min_length=1, examples=["Rahul Das"])
    city: str = Field(..., examples=["Delhi"])
    age: int = Field(..., gt=0, lt=120, description="Age in years")
    gender: Literal["male", "female", "others"]
    height: float = Field(..., gt=0, description="Height in metres")
    weight: float = Field(..., gt=0, description="Weight in kg")

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal"
        elif self.bmi < 30:
            return "Overweight"
        return "Obese"


class PatientUpdate(BaseModel):
    """For EDITING: every field is optional, so you send only what changes."""
    name: Optional[str] = Field(None, min_length=1)
    city: Optional[str] = None
    age: Optional[int] = Field(None, gt=0, lt=120)
    gender: Optional[Literal["male", "female", "others"]] = None
    height: Optional[float] = Field(None, gt=0)
    weight: Optional[float] = Field(None, gt=0)

@app.get("/")
def hello():
    return {"message": "Patient Management System API is running."}

@app.get("/about/patient-management-system")
def about_tanishk():
    return {"message": "Fully functional Patient Management System API for managing patient records, appointments, and medical history."}

@app.get("/view")
def view():
    data = load_data()
    return data
@app.get("/filter")
def filter_patients(
    city: Optional[str] = Query(None, description="Filter by city"),
    min_age: Optional[int] = Query(None, description="Minimum age of the patient"),
    max_age: Optional[int] = Query(None, description="Maximum age of the patient"),
    gender: Optional[str] = Query(None, description="Filter by gender")
):
    data = load_data()
    results = {}
    for pid, p in data.items():
        if city and p["city"].lower() != city.lower():
            continue
        if gender and p["gender"].lower() != gender.lower():
            continue
        if min_age is not None and p["age"] < min_age:
            continue
        if max_age is not None and p["age"] > max_age:
            continue
        results[pid] = p

    if not results:
        raise HTTPException(status_code=404, detail="No matching patient found")
    return results


@app.post("/create", status_code=201)
def create_patient(patient: Patient):
    """Add a NEW patient. FastAPI validates the JSON body using the Patient model."""
    data = load_data()
    if patient.id in data:
        raise HTTPException(status_code=400, detail=f"Patient {patient.id} already exists")

    # model_dump() turns the model into a dict (including bmi & verdict); drop id
    # because it's already the key in the JSON file.
    data[patient.id] = patient.model_dump(exclude={"id"})
    save_data(data)
    return {"message": "Patient created successfully", "patient": data[patient.id]}


@app.put("/edit/{patient_id}")
def update_patient(
    patient_update: PatientUpdate,
    patient_id: str = Path(..., description="Id of the patient to edit", examples=["P001"]),
):
    """Change any fields of an EXISTING patient. Only the fields you send are changed."""
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    existing = data[patient_id]
    # exclude_unset=True -> only the fields the client actually sent
    changes = patient_update.model_dump(exclude_unset=True)
    existing.update(changes)

    # Re-build a full Patient so bmi and verdict are recalculated if height/weight changed
    existing.pop("bmi", None)
    existing.pop("verdict", None)
    updated = Patient(id=patient_id, **existing)

    data[patient_id] = updated.model_dump(exclude={"id"})
    save_data(data)
    return {"message": "Patient updated successfully", "patient": data[patient_id]}


@app.delete("/delete/{patient_id}")
def delete_patient(
    patient_id: str = Path(..., description="Id of the patient to delete", examples=["P001"]),
):
    """Remove a patient permanently from patients.json."""
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    deleted = data.pop(patient_id)   # pop removes the key AND gives back its value
    save_data(data)
    return {"message": f"Patient {patient_id} deleted successfully", "patient": deleted}