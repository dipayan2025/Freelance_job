from fastapi import APIRouter, Depends
from app.core.dependencies import get_current_active_user, get_current_user, require_role
from app.schemas.user import UserOut
from app.models.user import User

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserOut)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user

'''@router.get("/only-developers")
def dev_only(user: User = Depends(require_role("developer"))):
    return {"message": f"Welcome Developer {user.username}!"}'''
