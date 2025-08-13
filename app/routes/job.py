# app/routes/jobs.py
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.dependencies import get_db
from app.models.job import Job, JobStatus
from app.models.proposal import Proposal
from app.schemas.job import JobCreate, JobUpdate, JobOut
from app.models.user import User
from app.core.dependencies import get_current_user, require_role
from app.schemas.proposal import ProposalOut, ProposalStatus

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

@router.patch("/jobs/{job_id}/mark-submitted")
def mark_submitted(
    job_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Get the job
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Check if the current user is the assigned freelancer
    proposal = db.query(Proposal).filter(
        Proposal.job_id == job_id,
        Proposal.status == ProposalStatus.accepted,
        Proposal.freelancer_id == current_user.id
    ).first()

    if not proposal:
        raise HTTPException(status_code=403, detail="Not authorized to submit for review")

    # Update job status (or set a "submitted" flag if you have one)
    job.status = JobStatus.IN_PROGRESS
    db.commit()
    db.refresh(job)

    return {"message": "Job marked as submitted for review"}



@router.patch("/jobs/{job_id}/mark-completed")
def mark_completed(
    job_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    if job.client_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to mark this job as completed")

    job.status = JobStatus.CLOSED
    db.commit()

    return {"message": "Job marked as completed"}
@router.get("/jobs/{job_id}/proposals", response_model=List[ProposalOut])
def list_proposals_for_job(job_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    if job.client_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view proposals for this job")
    
    return job.proposals
@router.get("/jobs", response_model=List[JobOut])
def list_jobs(
    db: Session = Depends(get_db),
    status: Optional[JobStatus] = None,
    category: Optional[str] = None,
    min_budget: Optional[int] = None,
    max_budget: Optional[int] = None,
    sort_by: Optional[str] = Query(None, regex="^(budget|deadline)$"),
    order: Optional[str] = Query("asc", regex="^(asc|desc)$"),
    skip: int = 0,
    limit: int = 10
):
    query = db.query(Job)

    # Filters
    if status:
        query = query.filter(Job.status == status)
    if category:
        query = query.filter(Job.category.ilike(f"%{category}%"))
    if min_budget is not None:
        query = query.filter(Job.budget >= min_budget)
    if max_budget is not None:
        query = query.filter(Job.budget <= max_budget)

    # Sorting
    if sort_by:
        sort_column = getattr(Job, sort_by)
        if order == "desc":
            sort_column = sort_column.desc()
        query = query.order_by(sort_column)

    jobs = query.offset(skip).limit(limit).all()
    return jobs
def check_job_ownership(job: Job, user: User):
    if job.client_id != user.id:
        raise HTTPException(status_code=403, detail="Not authorized for this job")

def check_proposal_ownership(proposal: Proposal, user: User):
    if proposal.freelancer_id != user.id and proposal.client_id != user.id:
        raise HTTPException(status_code=403, detail="Not authorized for this proposal")
@router.get("/jobs/{job_id}/proposals", response_model=List[ProposalOut])
def list_proposals(
    job_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
    status: Optional[ProposalStatus] = None,
    skip: int = 0,
    limit: int = 10
):
    # Check if job exists
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Only the job's client can see proposals
    if job.client_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view proposals for this job")

    # Build query
    query = db.query(Proposal).filter(Proposal.job_id == job_id)
    if status:
        query = query.filter(Proposal.status == status)

    proposals = query.offset(skip).limit(limit).all()
    return proposals