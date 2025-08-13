# app/routes/proposal.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.models.user import User
from app.schemas.proposal import ProposalCreate, ProposalDecision, ProposalOut
from app.models.proposal import Proposal, ProposalStatus, ProposalUpdate
from app.models.proposal import Proposal, ProposalStatus
from app.models.job import Job, JobStatus
from app.core.dependencies import get_db, require_role, get_current_user
from pydantic import BaseModel
from app.models.proposal import ProposalStatus
from fastapi import HTTPException, status

class ProposalStatusUpdate(BaseModel):
    status: ProposalStatus
router = APIRouter(prefix="/proposals", tags=["Proposals"])

@router.post("/jobs/{job_id}/proposals", response_model=ProposalOut)
def submit_proposal(
    job_id: int,
    proposal_data: ProposalCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_role("freelancer"))
):
    job = db.query(Job).filter(Job.id == job_id, Job.status == JobStatus.OPEN).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found or closed")

    # Prevent duplicate proposals
    existing = db.query(Proposal).filter(
        Proposal.job_id == job_id,
        Proposal.freelancer_id == current_user.id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Proposal already submitted")

    proposal = Proposal(**proposal_data.dict(), job_id=job_id, freelancer_id=current_user.id)
    db.add(proposal)
    db.commit()
    db.refresh(proposal)
    return proposal

@router.get("/mine", response_model=List[ProposalOut])
def list_own_proposals(db: Session = Depends(get_db), current_user=Depends(require_role("freelancer"))):
    return db.query(Proposal).filter(Proposal.freelancer_id == current_user.id).all()


@router.patch("/proposals/{proposal_id}")
def update_proposal_status(
    proposal_id: int,
    status_update: ProposalStatusUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # Find the proposal
    proposal = db.query(Proposal).filter(Proposal.id == proposal_id).first()
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")

    # Ensure current user is the job owner
    if proposal.client_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this proposal")

    # If accepting, ensure no other proposal for the job is already accepted
    if status_update.status == ProposalStatus.ACCEPTED:
        already_accepted = db.query(Proposal).filter(
            Proposal.job_id == proposal.job_id,
            Proposal.status == ProposalStatus.ACCEPTED
        ).first()
        if already_accepted and already_accepted.id != proposal.id:
            raise HTTPException(status_code=400, detail="A proposal has already been accepted for this job")

        # Mark job as in progress when proposal is accepted
        job = db.query(Job).filter(Job.id == proposal.job_id).first()
        if job:
            job.status = "in_progress"  # or JobStatus.IN_PROGRESS if you use enums

    # If rejected, just update proposal status (job stays open unless needed)
    proposal.status = status_update.status

    db.commit()
    db.refresh(proposal)

    return {
        "message": f"Proposal {status_update.status.lower()} successfully",
        "proposal_id": proposal.id,
        "job_status": job.status if status_update.status == ProposalStatus.ACCEPTED else None
    }
@router.patch("/proposals/{proposal_id}", response_model=ProposalOut)
def update_proposal_status(proposal_id: int, update_data: ProposalUpdate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    proposal = db.query(Proposal).filter(Proposal.id == proposal_id).first()
    if not proposal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Proposal not found")
    if proposal.client_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this proposal")

    # Ensure only one ACCEPTED proposal per job
    if update_data.status == ProposalStatus.ACCEPTED:
        accepted_exists = db.query(Proposal).filter(
            Proposal.job_id == proposal.job_id,
            Proposal.status == ProposalStatus.ACCEPTED
        ).first()
        if accepted_exists:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="A proposal is already accepted for this job")

        # Update job status to IN_PROGRESS
        proposal.job.status = JobStatus.IN_PROGRESS

    proposal.status = update_data.status
    db.commit()
    db.refresh(proposal)
    return proposal

@router.put("/{proposal_id}/decision", response_model=ProposalOut)
def decide_proposal(
    proposal_id: int,
    decision: ProposalDecision,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Fetch proposal
    proposal = db.query(Proposal).filter(Proposal.id == proposal_id).first()
    if not proposal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Proposal not found")

    # Get the job linked to this proposal
    job = db.query(Job).filter(Job.id == proposal.job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    # Ensure current user is the client who posted the job
    if job.client_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to decide on this proposal")

    # Allow decision only if pending
    if proposal.status != ProposalStatus.PENDING:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Proposal already decided")

    # Update status
    if decision.decision not in [ProposalStatus.ACCEPTED, ProposalStatus.REJECTED]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid decision")

    proposal.status = decision.decision
    db.commit()
    db.refresh(proposal)

    return proposal