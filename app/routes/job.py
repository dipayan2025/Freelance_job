# app/routes/jobs.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.dependencies import get_db
from app.models.job import Job, JobStatus
from app.schemas.job import JobCreate, JobUpdate, JobOut
from app.models.user import User
from app.core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/jobs", tags=["Jobs"])

# POST /jobs (Client only)
@router.post("/", response_model=JobOut)
def create_job(
    job_data: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("client"))
):
    job = Job(**job_data.dict(), client_id=current_user.id)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job

# GET /jobs/mine (Client only)
@router.get("/mine", response_model=List[JobOut])
def list_my_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("client"))
):
    return db.query(Job).filter(Job.client_id == current_user.id).all()

# PATCH /jobs/{id} (Client + ownership check)
@router.patch("/{job_id}", response_model=JobOut)
def update_job(
    job_id: int,
    job_data: JobUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("client"))
):
    job = db.query(Job).filter(Job.id == job_id, Job.client_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found or not owned by you")

    for field, value in job_data.dict(exclude_unset=True).items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)
    return job


# app/routes/job.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.schemas.job import JobCreate, JobUpdate, JobOut
from app.models.job import Job, JobStatus
from app.core.dependencies import get_db, require_role, get_current_user

router = APIRouter(prefix="/jobs", tags=["Jobs"])

@router.post("/", response_model=JobOut)
def create_job(job_data: JobCreate, db: Session = Depends(get_db), current_user=Depends(require_role("client"))):
    job = Job(**job_data.dict(), client_id=current_user.id)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job

@router.get("/mine", response_model=List[JobOut])
def list_own_jobs(db: Session = Depends(get_db), current_user=Depends(require_role("client"))):
    return db.query(Job).filter(Job.client_id == current_user.id).all()

@router.patch("/{job_id}", response_model=JobOut)
def update_job(job_id: int, job_data: JobUpdate, db: Session = Depends(get_db), current_user=Depends(require_role("client"))):
    job = db.query(Job).filter(Job.id == job_id, Job.client_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    for key, value in job_data.dict(exclude_unset=True).items():
        setattr(job, key, value)
    db.commit()
    db.refresh(job)
    return job
