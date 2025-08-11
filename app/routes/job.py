from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app import models, schemas, database
from app.core import dependencies as deps
from app.models.job import JobStatus
from app.models.proposol import ProposalStatus
from app.schemas.job import JobCreate, JobOut, JobUpdate
from app.core.dependencies import get_db
router = APIRouter(prefix="/jobs", tags=["Jobs"])

# 1. Create Job (Client only)
@router.post("/", response_model=JobOut)
def create_job(
    job_data: JobCreate,
    db: Session = Depends(deps.get_db),
    current_user=Depends(deps.get_current_user)
):
    if current_user.role != "client":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only clients can create jobs.")

    new_job = models.Job(
        title=job_data.title,
        description=job_data.description,
        budget=job_data.budget,
        client_id=current_user.id
    )
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job


# 2. List own jobs (Client)
@router.get("/mine", response_model=List[JobOut])
def list_my_jobs(
    db: Session = Depends(deps.get_db),
    current_user=Depends(deps.get_current_user)
):
    if current_user.role != "client":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only clients can view their jobs.")
    
    return db.query(models.Job).filter(models.Job.client_id == current_user.id).all()


# 3. Update or Close Job (Client & ownership check)
@router.patch("/{job_id}", response_model=JobOut)
def update_job(
    job_id: int,
    job_data: JobUpdate,
    db: Session = Depends(deps.get_db),
    current_user=Depends(deps.get_current_user)
):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")
    
    if job.client_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this job.")
    
    for field, value in job_data.dict(exclude_unset=True).items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)
    return job
# List open jobs (with optional filters)
@router.get("/", response_model=List[JobOut])
def browse_jobs(
    category: str = None,
    min_budget: int = None,
    max_budget: int = None,
    db: Session = Depends(deps.get_db)
):
    query = db.query(models.Job).filter(models.Job.status == JobStatus.OPEN)

    if category:
        query = query.filter(models.Job.category == category)
    if min_budget is not None:
        query = query.filter(models.Job.budget >= min_budget)
    if max_budget is not None:
        query = query.filter(models.Job.budget <= max_budget)

    return query.all()


# View job details
@router.get("/{job_id}", response_model=JobOut)
def get_job_detail(job_id: int, db: Session = Depends(deps.get_db)):
    job = db.query(models.Job).filter(
        models.Job.id == job_id,
        models.Job.status == JobStatus.OPEN
    ).first()

    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found or not open.")

    return job


# Freelancer marks job as submitted for review
@router.patch("/{job_id}/mark-submitted", response_model=JobOut)
def mark_job_submitted(
    job_id: int,
    db: Session = Depends(deps.get_db),
    current_user=Depends(deps.get_current_user)
):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    # Must be assigned freelancer
    accepted_proposal = db.query(models.Proposal).filter(
        models.Proposal.job_id == job.id,
        models.Proposal.status == ProposalStatus.ACCEPTED
    ).first()

    if not accepted_proposal or accepted_proposal.freelancer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to submit this job.")

    if job.status != JobStatus.IN_PROGRESS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Job not in progress.")

    job.status = JobStatus.SUBMITTED_FOR_REVIEW
    db.commit()
    db.refresh(job)
    return job


# Client marks job as completed
@router.patch("/{job_id}/mark-completed", response_model=JobOut)
def mark_job_completed(
    job_id: int,
    db: Session = Depends(deps.get_db),
    current_user=Depends(deps.get_current_user)
):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    if job.client_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to complete this job.")

    if job.status != JobStatus.SUBMITTED_FOR_REVIEW:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Job not submitted for review.")

    job.status = JobStatus.COMPLETED
    db.commit()
    db.refresh(job)
    return job
