from fastapi import APIRouter, Depends
from app.core.dependencies import get_current_user
from app.schemas.user import UserOut
from app.models.user import User

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserOut)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/jobs/mine")
def get_my_jobs(current_user: User = Depends(get_current_user)):
    return {"message": f"Hello, {current_user.name}"}


'''@router.get("/only-developers")
def dev_only(user: User = Depends(require_role("developer"))):
    return {"message": f"Welcome Developer {user.username}!"}'''
