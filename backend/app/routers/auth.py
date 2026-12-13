from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Tactic, User
from app.routers.tactics import sync_tactics_id_sequence
from app.schemas import (
    APIResponse,
    AssignCoachRequest,
    PasswordChangeRequest,
    UserLogin,
    UserRegister,
    UserResponse,
)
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
        path="/",
    )


def serialize_user(user_obj: User, db: Session) -> dict:
    mgr_email = None
    if user_obj.manager_id:
        mgr = db.query(User).filter(User.id == user_obj.manager_id).first()
        if mgr:
            mgr_email = mgr.email
    return UserResponse(
        id=user_obj.id,
        username=user_obj.username or user_obj.email.split("@")[0],
        email=user_obj.email,
        role=user_obj.role,
        club=user_obj.club or "FC Barcelona",
        manager_id=user_obj.manager_id,
        manager_email=mgr_email,
        created_at=user_obj.created_at,
    ).model_dump()


@router.post("/register", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_in: UserRegister, response: Response, db: Session = Depends(get_db)):
    normalized_email = user_in.email.strip().lower()
    cleaned_username = user_in.username.strip()

    existing_email = db.query(User).filter(func.lower(User.email) == normalized_email).first()
    if existing_email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email is already registered")

    existing_username = db.query(User).filter(func.lower(User.username) == cleaned_username.lower()).first()
    if existing_username:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username is already taken")

    assigned_manager_id = None
    resolved_club = user_in.club
    if user_in.role == "user" and user_in.manager_email:
        manager_record = db.query(User).filter(func.lower(User.email) == user_in.manager_email.lower(), User.role == "admin").first()
        if not manager_record:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Head Manager (admin) email not found")
        assigned_manager_id = manager_record.id
        resolved_club = manager_record.club or resolved_club

    new_user = User(
        username=cleaned_username,
        email=normalized_email,
        password_hash=hash_password(user_in.password),
        role=user_in.role,
        club=resolved_club,
        manager_id=assigned_manager_id,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token(new_user.id, new_user.email, new_user.role)
    attach_auth_cookie(response, token)
    return APIResponse(success=True, message="User registered successfully", data=serialize_user(new_user, db))


@router.post("/login", response_model=APIResponse)
def login_user(credentials: UserLogin, response: Response, db: Session = Depends(get_db)):
    user_record = db.query(User).filter(User.email == credentials.email).first()
    if not user_record or not verify_password(credentials.password, user_record.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = create_access_token(user_record.id, user_record.email, user_record.role)
    attach_auth_cookie(response, token)
    return APIResponse(success=True, message="Login successful", data=serialize_user(user_record, db))


@router.post("/logout", response_model=APIResponse)
def logout_user(response: Response):
    response.delete_cookie(key="token", path="/", httponly=True, secure=COOKIE_SECURE, samesite="strict")
    return APIResponse(success=True, message="Logged out successfully", data=None)


@router.delete("/account", response_model=APIResponse)
def delete_own_account(
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    db.query(User).filter(User.manager_id == current_user.id).update(
        {User.manager_id: None}, synchronize_session=False
    )
    db.query(Tactic).filter(Tactic.owner_id == current_user.id).delete(synchronize_session=False)
    db.delete(current_user)
    db.commit()
    sync_tactics_id_sequence(db)
    db.commit()
    response.delete_cookie(key="token", path="/", httponly=True, secure=COOKIE_SECURE, samesite="strict")
    return APIResponse(success=True, message="Account permanently deleted", data=None)


@router.get("/me", response_model=APIResponse)
def read_current_user(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return APIResponse(success=True, message="Authenticated user profile", data=serialize_user(current_user, db))


@router.post("/change-password", response_model=APIResponse)
def change_password(payload: PasswordChangeRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(payload.old_password, current_user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
    current_user.password_hash = hash_password(payload.new_password)
    db.commit()
    return APIResponse(success=True, message="Password updated successfully", data=None)


@router.get("/admin/users", response_model=APIResponse)
def list_underworking_coaches(admin_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    coaches = (
        db.query(User)
        .filter(User.role == "user", User.manager_id == admin_user.id)
        .order_by(User.id.asc())
        .all()
    )
    serialized = []
    for index in range(len(coaches)):
        serialized.append(serialize_user(coaches[index], db))
    return APIResponse(
        success=True,
        message=f"Underworking coaches for {admin_user.email}",
        data=serialized,
    )


@router.post("/admin/assign-coach", response_model=APIResponse)
def assign_underworking_coach(
    payload: AssignCoachRequest,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    coach = db.query(User).filter(User.email == payload.coach_email, User.role == "user").first()
    if not coach:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coach account not found")
    coach.manager_id = admin_user.id
    coach.club = admin_user.club or coach.club
    db.commit()
    db.refresh(coach)
    return APIResponse(
        success=True,
        message=f"Coach {coach.email} assigned under Head Manager {admin_user.email}",
        data=serialize_user(coach, db),
    )
