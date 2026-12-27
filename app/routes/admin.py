from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.dependencies.permissions import admin_required
from app.models.user import User
from app.models.document import Document
from app.models.message import Message
from app.database.database import get_db


router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


# Admin dashboard
@router.get("/dashboard")
def admin_dashboard(
    current_user: User = Depends(admin_required),
    db: Session = Depends(get_db)
):

    # Count all registered users
    total_users = db.query(User).count()

    # Count all uploaded PDFs
    total_documents = db.query(Document).count()

    # Count all user questions
    total_questions = db.query(Message).filter(
        Message.role == "user"
    ).count()

    # Return dashboard information
    return {
        "message": "Welcome to Admin Dashboard",
        "admin": current_user.name,
        "total_users": total_users,
        "total_documents": total_documents,
        "total_questions": total_questions
    }

# View all registered users
@router.get("/users")
def get_all_users(
    current_user: User = Depends(admin_required),
    db: Session = Depends(get_db)
):

    # Get all users from the database
    users = db.query(User).all()

    # Return user information
    return [
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active,
            "created_at": user.created_at
        }
        for user in users
    ]


# Ban a user account
@router.put("/users/{user_id}/ban")
def ban_user(
    user_id: int,
    current_user: User = Depends(admin_required),
    db: Session = Depends(get_db)
):

    # Find the selected user
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    # Check whether the user exists
    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Prevent admin from banning their own account
    if user.id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="You cannot ban your own account"
        )

    # Update account status
    user.is_active = False

    # Save changes to PostgreSQL
    db.commit()
    db.refresh(user)

    return {
        "message": "User account banned successfully",
        "user_id": user.id,
        "is_active": user.is_active
    }


# Unban a user account
@router.put("/users/{user_id}/unban")
def unban_user(
    user_id: int,
    current_user: User = Depends(admin_required),
    db: Session = Depends(get_db)
):

    # Find the selected user
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    # Check whether the user exists
    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Activate the user account
    user.is_active = True

    # Save changes to PostgreSQL
    db.commit()
    db.refresh(user)

    return {
        "message": "User account unbanned successfully",
        "user_id": user.id,
        "is_active": user.is_active
    }
