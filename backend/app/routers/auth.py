from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import APIResponse, PasswordChangeRequest, UserLogin, UserRegister, UserResponse
from app.security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    COOKIE_SECURE,
    create_access_token,
    get_current_user,
    hash_password,
    require_admin,
    verify_password,
)

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


def attach_auth_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key="token",
        value=token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/",
    )


@router.post("/register", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_in: UserRegister, response: Response, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email is already registered")

    new_user = User(email=user_in.email, password_hash=hash_password(user_in.password), role=user_in.role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token(new_user.id, new_user.email, new_user.role)
    attach_auth_cookie(response, token)
    return APIResponse(success=True, message="User registered successfully", data=UserResponse.model_validate(new_user).model_dump())


@router.post("/login", response_model=APIResponse)
def login_user(credentials: UserLogin, response: Response, db: Session = Depends(get_db)):
    user_record = db.query(User).filter(User.email == credentials.email).first()
    if not user_record or not verify_password(credentials.password, user_record.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = create_access_token(user_record.id, user_record.email, user_record.role)
    attach_auth_cookie(response, token)
    return APIResponse(success=True, message="Login successful", data=UserResponse.model_validate(user_record).model_dump())


@router.post("/logout", response_model=APIResponse)
def logout_user(response: Response):
    response.delete_cookie(key="token", path="/", httponly=True, secure=COOKIE_SECURE, samesite="strict")
    return APIResponse(success=True, message="Logged out successfully", data=None)


@router.get("/me", response_model=APIResponse)
def read_current_user(current_user: User = Depends(get_current_user)):
    return APIResponse(success=True, message="Authenticated user profile", data=UserResponse.model_validate(current_user).model_dump())


@router.post("/change-password", response_model=APIResponse)
def change_password(payload: PasswordChangeRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(payload.old_password, current_user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
    current_user.password_hash = hash_password(payload.new_password)
    db.commit()
    return APIResponse(success=True, message="Password updated successfully", data=None)


@router.get("/admin/users", response_model=APIResponse)
def list_all_users_admin(admin_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id.asc()).all()
    serialized = []
    for index in range(len(users)):
        serialized.append(UserResponse.model_validate(users[index]).model_dump())
    return APIResponse(success=True, message=f"Admin user directory retrieved by {admin_user.email}", data=serialized)
