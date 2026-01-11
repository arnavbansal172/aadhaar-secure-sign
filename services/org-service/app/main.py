from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="Aadhaar Organization Registry")

# --- Data Models ---
class Employee(BaseModel):
    uid: str
    name: str
    role: str

class Organization(BaseModel):
    id: str
    name: str
    type: str  # e.g., "Government", "Private", "Healthcare"
    employees: List[Employee] = []

class OrgRegistration(BaseModel):
    name: str
    type: str

# --- Mock Database ---
# Pre-populating with some demo organizations
db = {
    "org_supreme_court": Organization(
        id="org_supreme_court",
        name="Supreme Court of India",
        type="Government",
        employees=[
            Employee(uid="999999991234", name="Hon. Justice Sharma", role="Judge"),
            Employee(uid="111122223333", name="Registrar General", role="Admin")
        ]
    ),
    "org_apollo_hospital": Organization(
        id="org_apollo_hospital",
        name="Apollo Hospitals",
        type="Healthcare",
        employees=[
            Employee(uid="888888884321", name="Dr. A. Gupta", role="Chief Surgeon")
        ]
    )
}

# --- API Endpoints ---

@app.get("/")
def read_root():
    return {"message": "Aadhaar Organization Service is Running"}

@app.get("/orgs", response_model=List[Organization])
def list_organizations():
    return list(db.values())

@app.post("/register", response_model=Organization)
def register_org(org: OrgRegistration):
    org_id = f"org_{org.name.lower().replace(' ', '_')}"
    if org_id in db:
        raise HTTPException(status_code=400, detail="Organization already exists")
    
    new_org = Organization(id=org_id, name=org.name, type=org.type)
    db[org_id] = new_org
    return new_org

class VerificationRequest(BaseModel):
    org_id: str
    uid: str

@app.post("/verify-employee")
def verify_employee(req: VerificationRequest):
    org = db.get(req.org_id)
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Check if Employee exists in this Org
    for emp in org.employees:
        if emp.uid == req.uid:
            return {
                "verified": True,
                "role": emp.role,
                "org_name": org.name,
                "employee_name": emp.name
            }
            
    return {"verified": False, "reason": "UID not found in Organization records"}
