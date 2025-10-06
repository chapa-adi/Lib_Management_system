from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List
from app.data_base import get_session
from app.models import User, UserCreate, UserLogin, UserRole
from app.utils import hash_password, verify_password
from app.auth import create_access_token
from app.dependencies import get_current_user, require_admin

router = APIRouter(prefix="/users", tags=["Users"])

# -----------------------------
# ✅ REGISTER NEW USER
# -----------------------------
@router.post("/register")
def register_user(user: UserCreate, session: Session = Depends(get_session)):
    existing = session.exec(select(User).where(User.email == user.email)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_pw = hash_password(user.password)
    db_user = User(
        name=user.name,
        email=user.email,
        role=user.role,
        password_hash=hashed_pw,
    )
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return {"message": "User registered successfully", "user_id": db_user.id}


# -----------------------------
# ✅ LOGIN AND RETURN JWT TOKEN
# -----------------------------
@router.post("/login")
def login(user: UserLogin, session: Session = Depends(get_session)):
    db_user = session.exec(select(User).where(User.email == user.email)).first()
    if not db_user or not verify_password(user.password, db_user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token({"sub": db_user.email, "role": db_user.role})
    return {"access_token": access_token, "token_type": "bearer"}


# -----------------------------
# ✅ GET CURRENT USER (any logged-in user)
# -----------------------------
@router.get("/me", response_model=User)
def get_my_profile(current_user: User = Depends(get_current_user)):
    return current_user


# -----------------------------
# ✅ ADMIN: VIEW ALL USERS
# -----------------------------
@router.get("/", response_model=List[User])
def get_all_users(
    session: Session = Depends(get_session),
    user: User = Depends(require_admin)
):
    users = session.exec(select(User)).all()
    return users


# -----------------------------
# ✅ ADMIN: DELETE A USER
# -----------------------------
@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    session: Session = Depends(get_session),
    admin: User = Depends(require_admin)
):
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    session.delete(user)
    session.commit()
    return {"message": f"User with ID {user_id} deleted successfully"}
