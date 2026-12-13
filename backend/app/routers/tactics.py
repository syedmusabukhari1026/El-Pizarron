from sqlalchemy import text
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Tactic, User
from app.schemas import APIResponse, TacticCreate, TacticResponse, TacticUpdate
from app.security import decrypt_secret, encrypt_secret, get_current_user


def sync_tactics_id_sequence(db: Session) -> None:
    bind = db.get_bind()
    if bind is None:
        return
    dialect = bind.dialect.name
    if dialect == "postgresql":
        db.execute(
            text(
                "SELECT setval(pg_get_serial_sequence('tactics', 'id'), "
                "COALESCE((SELECT MAX(id) FROM tactics), 0) + 1, false)"
            )
        )
    elif dialect == "sqlite":
        max_id = db.execute(text("SELECT COALESCE(MAX(id), 0) FROM tactics")).scalar() or 0
        if max_id == 0:
            db.execute(text("DELETE FROM sqlite_sequence WHERE name = 'tactics'"))
        else:
            db.execute(text("UPDATE sqlite_sequence SET seq = :val WHERE name = 'tactics'"), {"val": max_id})


router = APIRouter(prefix="/api/v1/tactics", tags=["Tactics"])


def rival_club_for(club_name: str) -> str:
    return "Real Madrid" if (club_name or "FC Barcelona") == "FC Barcelona" else "FC Barcelona"


def safe_decrypt_lineup(cipher_text: str | None) -> str:
    if not cipher_text:
        return ""
    try:
        return decrypt_secret(cipher_text)
    except Exception:
        return ""


def serialize_tactic(
    tactic_record: Tactic,
    owner_email: str | None = None,
    owner_club: str | None = None,
    owner_username: str | None = None,
) -> dict:
    resolved_email = owner_email
    resolved_club = owner_club
    resolved_username = owner_username
    if tactic_record.owner is not None:
        if resolved_email is None:
            resolved_email = tactic_record.owner.email
        if resolved_club is None:
            resolved_club = tactic_record.owner.club
        if resolved_username is None:
            resolved_username = tactic_record.owner.username
    return TacticResponse(
        id=tactic_record.id,
        title=tactic_record.title,
        opponent=tactic_record.opponent,
        formation=tactic_record.formation,
        notes=tactic_record.notes,
        secret_lineup=safe_decrypt_lineup(tactic_record.secret_lineup),
        opponent_lineup_analysis=tactic_record.opponent_lineup_analysis,
        status=tactic_record.status,
        owner_id=tactic_record.owner_id,
        owner_username=resolved_username,
        owner_email=resolved_email,
        owner_club=resolved_club or "FC Barcelona",
        created_at=tactic_record.created_at,
        updated_at=tactic_record.updated_at,
    ).model_dump()


def get_accessible_tactic(tactic_id: int, current_user: User, db: Session) -> Tactic:
    tactic_record = db.query(Tactic).filter(Tactic.id == tactic_id).first()
    if not tactic_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tactic record not found")

    if current_user.role == "admin":
        owner = db.query(User).filter(User.id == tactic_record.owner_id).first()
        if not owner or owner.manager_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This coach does not report to your Head Manager account",
            )
        return tactic_record

    if tactic_record.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tactic record not found")
    return tactic_record


@router.post("", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
def create_tactic(tactic_in: TacticCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Head Managers review and edit underworking coaches' lineups rather than creating personal plans",
        )

    coach_club = current_user.club or "FC Barcelona"
    expected_opponent = rival_club_for(coach_club)
    if tactic_in.opponent != expected_opponent:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{coach_club} coaches can only save {coach_club} starting lineups against {expected_opponent}",
        )

    raw_secret = (tactic_in.secret_lineup or "").strip()
    raw_opponent = (tactic_in.opponent_lineup_analysis or "").strip()
    if not raw_secret and not raw_opponent:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide a Secret Starting Lineup or an Opponent Predicted Lineup",
        )

    new_tactic = Tactic(
        title=tactic_in.title,
        opponent=expected_opponent,
        formation=tactic_in.formation,
        notes=tactic_in.notes,
        secret_lineup=encrypt_secret(raw_secret) if raw_secret else None,
        opponent_lineup_analysis=raw_opponent or None,
        status=tactic_in.status,
        owner_id=current_user.id,
    )
    sync_tactics_id_sequence(db)
    db.add(new_tactic)
    db.commit()
    db.refresh(new_tactic)
    return APIResponse(
        success=True,
        message="Tactic created",
        data=serialize_tactic(new_tactic, current_user.email, coach_club, current_user.username),
    )


@router.get("", response_model=APIResponse)
def list_tactics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role == "admin":
        rows = (
            db.query(Tactic, User.email, User.club, User.username)
            .join(User, Tactic.owner_id == User.id)
            .filter(User.role == "user", User.manager_id == current_user.id)
            .order_by(Tactic.id.asc())
            .all()
        )
        items = []
        for index in range(len(rows)):
            tactic_obj, coach_email, coach_club, coach_username = rows[index]
            items.append(serialize_tactic(tactic_obj, coach_email, coach_club, coach_username))
        return APIResponse(success=True, message="Underworking coaches' tactics retrieved", data=items)

    records = db.query(Tactic).filter(Tactic.owner_id == current_user.id).order_by(Tactic.id.asc()).all()
    items = []
    for index in range(len(records)):
        items.append(serialize_tactic(records[index], current_user.email, current_user.club, current_user.username))
    return APIResponse(success=True, message="Tactics retrieved", data=items)


@router.get("/{tactic_id}", response_model=APIResponse)
def get_tactic(tactic_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = get_accessible_tactic(tactic_id, current_user, db)
    return APIResponse(success=True, message="Tactic retrieved", data=serialize_tactic(record))


@router.put("/{tactic_id}", response_model=APIResponse)
def update_tactic(tactic_id: int, tactic_in: TacticUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = get_accessible_tactic(tactic_id, current_user, db)
    if tactic_in.title is not None:
        record.title = tactic_in.title
    if tactic_in.opponent is not None:
        record.opponent = tactic_in.opponent
    if tactic_in.formation is not None:
        record.formation = tactic_in.formation
    if tactic_in.notes is not None:
        record.notes = tactic_in.notes
    if tactic_in.secret_lineup is not None:
        cleaned_secret = tactic_in.secret_lineup.strip()
        record.secret_lineup = encrypt_secret(cleaned_secret) if cleaned_secret else None
    if tactic_in.opponent_lineup_analysis is not None:
        record.opponent_lineup_analysis = tactic_in.opponent_lineup_analysis.strip() or None
    if tactic_in.status is not None:
        record.status = tactic_in.status

    if not record.secret_lineup and not record.opponent_lineup_analysis:
        deleted_id = record.id
        db.delete(record)
        db.commit()
        sync_tactics_id_sequence(db)
        db.commit()
        return APIResponse(success=True, message="Tactic deleted", data={"deleted_id": deleted_id})

    db.commit()
    db.refresh(record)
    return APIResponse(success=True, message="Tactic updated", data=serialize_tactic(record))


@router.delete("/{tactic_id}", response_model=APIResponse)
def delete_tactic(tactic_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = get_accessible_tactic(tactic_id, current_user, db)
    db.delete(record)
    db.commit()
    sync_tactics_id_sequence(db)
    db.commit()
    return APIResponse(success=True, message="Tactic deleted", data={"deleted_id": tactic_id})
