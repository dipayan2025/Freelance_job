# app/routes/proposal.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.schemas.proposal import ProposalCreate, ProposalOut
from app.models.proposal import Proposal, ProposalStatus
from app.models.proposal import Proposal, ProposalStatus
from app.models.job import Job, JobStatus
from app.core.dependencies import get_db, require_role, get_current_user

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
