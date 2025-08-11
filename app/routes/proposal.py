from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app import models, schemas, database
from app.core import dependencies as deps
from app.models.proposol import ProposalStatus
from app.models.job import JobStatus
from app.schemas.proposal import ProposalCreate, ProposalOut
router = APIRouter(prefix="/proposals", tags=["Proposals"])


# Submit a proposal
@router.post("/jobs/{job_id}/proposals", response_model=ProposalOut)
def submit_proposal(
    job_id: int,
    proposal_data: ProposalCreate,
    db: Session = Depends(deps.get_db),
    current_user=Depends(deps.get_current_user)
):
    if current_user.role != "freelancer":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only freelancers can submit proposals.")

    job = db.query(models.Job).filter(models.Job.id == job_id, models.Job.status == JobStatus.OPEN).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found or not open.")

    # Prevent duplicate proposals
    existing_proposal = db.query(models.Proposal).filter(
        models.Proposal.job_id == job_id,
        models.Proposal.freelancer_id == current_user.id
    ).first()
    if existing_proposal:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You already submitted a proposal for this job.")

    proposal = models.Proposal(
        bid=proposal_data.bid,
        message=proposal_data.message,
        timeline_days=proposal_data.timeline_days,
        job_id=job_id,
        freelancer_id=current_user.id
    )
    db.add(proposal)
    db.commit()
    db.refresh(proposal)
    return proposal


# List my proposals
@router.get("/mine", response_model=List[ProposalOut])
def list_my_proposals(
    db: Session = Depends(deps.get_db),
    current_user=Depends(deps.get_current_user)
):
    if current_user.role != "freelancer":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only freelancers can view their proposals.")

    return db.query(models.Proposal).filter(models.Proposal.freelancer_id == current_user.id).all()

# List all proposals for a job (Client only, must own job)
@router.get("/jobs/{job_id}/proposals", response_model=List[ProposalOut])
def list_proposals_for_job(
    job_id: int,
    db: Session = Depends(deps.get_db),
    current_user=Depends(deps.get_current_user)
):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    if job.client_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view proposals for this job.")

    return db.query(models.Proposal).filter(models.Proposal.job_id == job_id).all()


# Accept or reject a proposal
@router.patch("/{proposal_id}", response_model=ProposalOut)
def manage_proposal(
    proposal_id: int,
    action: str,  # "accept" or "reject"
    db: Session = Depends(deps.get_db),
    current_user=Depends(deps.get_current_user)
):
    proposal = db.query(models.Proposal).filter(models.Proposal.id == proposal_id).first()

    if not proposal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Proposal not found.")

    job = db.query(models.Job).filter(models.Job.id == proposal.job_id).first()

    if job.client_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to manage proposals for this job.")

    if action not in ["accept", "reject"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid action.")

    # Ensure only one acceptance per job
    if action == "accept":
        if job.status != JobStatus.OPEN:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Job is not open for acceptance.")

        # Mark all other proposals as rejected
        db.query(models.Proposal).filter(
            models.Proposal.job_id == job.id,
            models.Proposal.id != proposal.id
        ).update({models.Proposal.status: ProposalStatus.REJECTED})

        # Accept the chosen proposal
        proposal.status = ProposalStatus.ACCEPTED
        job.status = JobStatus.IN_PROGRESS

    elif action == "reject":
        if proposal.status == ProposalStatus.ACCEPTED:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot reject an already accepted proposal.")
        proposal.status = ProposalStatus.REJECTED

    db.commit()
    db.refresh(proposal)
    return proposal
