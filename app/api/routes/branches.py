
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models import Branch, User
from app.schemas.branch import BranchResponse


router = APIRouter(prefix="/branches", tags=["Branches"])


@router.get("/", response_model=BranchResponse)
def get_my_branch(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    branch = db.query(Branch).filter(
        Branch.id == current_user.branch_id
    ).first()

    if not branch:
        raise HTTPException(
            status_code=404,
            detail="Branch not found",
        )

    return branch


@router.get("/{branch_id}", response_model=BranchResponse)
def get_branch(
    branch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    branch = db.query(Branch).filter(
        Branch.id == branch_id,
        Branch.id == current_user.branch_id,
    ).first()

    if not branch:
        raise HTTPException(
            status_code=404,
            detail="Branch not found",
        )

    return branch
