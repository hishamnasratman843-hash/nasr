from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select
from .db import init_db, get_session
from .models import Phone, Part, Compatibility, RepairJob

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="SMART MOBILE PRO API", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=False, allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root():
    return {"name": "SMART MOBILE PRO", "status": "running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/phones")
def list_phones(q: Optional[str] = None, session: Session = Depends(get_session)):
    rows = session.exec(select(Phone)).all()
    if q:
        q = q.lower()
        rows = [p for p in rows if q in p.brand.lower() or q in p.model.lower() or q in p.model_code.lower()]
    return rows

@app.post("/phones", response_model=Phone)
def add_phone(phone: Phone, session: Session = Depends(get_session)):
    session.add(phone); session.commit(); session.refresh(phone); return phone

@app.get("/parts")
def list_parts(q: Optional[str] = None, session: Session = Depends(get_session)):
    rows = session.exec(select(Part)).all()
    if q:
        q = q.lower()
        rows = [p for p in rows if q in p.name.lower() or q in p.part_code.lower() or q in p.category.lower()]
    return rows

@app.post("/parts", response_model=Part)
def add_part(part: Part, session: Session = Depends(get_session)):
    session.add(part); session.commit(); session.refresh(part); return part

@app.post("/compatibility", response_model=Compatibility)
def add_compatibility(item: Compatibility, session: Session = Depends(get_session)):
    if not session.get(Phone, item.phone_id) or not session.get(Part, item.part_id):
        raise HTTPException(status_code=404, detail="Phone or part not found")
    if not item.evidence.strip():
        raise HTTPException(status_code=400, detail="Evidence/source is required")
    item.confidence = "verified"
    session.add(item); session.commit(); session.refresh(item); return item

@app.get("/compatibility")
def list_compatibility(phone_id: Optional[int] = None, part_id: Optional[int] = None, session: Session = Depends(get_session)):
    rows = session.exec(select(Compatibility)).all()
    if phone_id is not None: rows = [x for x in rows if x.phone_id == phone_id]
    if part_id is not None: rows = [x for x in rows if x.part_id == part_id]
    return rows

@app.get("/jobs")
def list_jobs(session: Session = Depends(get_session)):
    return session.exec(select(RepairJob)).all()

@app.post("/jobs", response_model=RepairJob)
def add_job(job: RepairJob, session: Session = Depends(get_session)):
    session.add(job); session.commit(); session.refresh(job); return job

@app.patch("/jobs/{job_id}")
def update_job(job_id: int, status: str, session: Session = Depends(get_session)):
    job = session.get(RepairJob, job_id)
    if not job: raise HTTPException(status_code=404, detail="Job not found")
    job.status = status; session.add(job); session.commit(); session.refresh(job); return job
