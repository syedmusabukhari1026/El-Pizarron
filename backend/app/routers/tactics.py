from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Tactic, User
from app.schemas import APIResponse, TacticCreate, TacticResponse, TacticUpdate
from app.security import decrypt_secret, encrypt_secret, get_current_user

router = APIRouter(prefix="/api/v1/tactics", tags=["Tactics"])


def serialize_tactic(tactic_record: Tactic) -> dict:
    return TacticResponse(
        id=tactic_record.id,
        title=tactic_record.title,
        opponent=tactic_record.opponent,
        formation=tactic_record.formation,
        notes=tactic_record.notes,
        secret_lineup=decrypt_secret(tactic_record.secret_lineup),
        status=tactic_record.status,
        owner_id=tactic_record.owner_id,
        created_at=tactic_record.created_at,
        updated_at=tactic_record.updated_at,
    ).model_dump()


def get_owned_tactic(tactic_id: int, owner_id: int, db: Session) -> Tactic:
    tactic_record = db.query(Tactic).filter(Tactic.id == tactic_id, Tactic.owner_id == owner_id).first()
    if not tactic_record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tactic record not found")
    return tactic_record


@router.post("", response_model=APIResponse, status_code=status.HTTP_201_CREATED)
def create_tactic(tactic_in: TacticCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_tactic = Tactic(
        title=tactic_in.title,
        opponent=tactic_in.opponent,
        formation=tactic_in.formation,
        notes=tactic_in.notes,
        secret_lineup=encrypt_secret(tactic_in.secret_lineup),
        status=tactic_in.status,
        owner_id=current_user.id,
    )
    db.add(new_tactic)
    db.commit()
    db.refresh(new_tactic)
    return APIResponse(success=True, message="Tactic created", data=serialize_tactic(new_tactic))


@router.get("", response_model=APIResponse)
def list_tactics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    records = db.query(Tactic).filter(Tactic.owner_id == current_user.id).order_by(Tactic.created_at.desc()).all()
    items = []
    for index in range(len(records)):
        items.append(serialize_tactic(records[index]))
    return APIResponse(success=True, message="Tactics retrieved", data=items)


@router.get("/{tactic_id}", response_model=APIResponse)
def get_tactic(tactic_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = get_owned_tactic(tactic_id, current_user.id, db)
    return APIResponse(success=True, message="Tactic retrieved", data=serialize_tactic(record))


@router.put("/{tactic_id}", response_model=APIResponse)
def update_tactic(tactic_id: int, tactic_in: TacticUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = get_owned_tactic(tactic_id, current_user.id, db)
    if tactic_in.title is not None:
        record.title = tactic_in.title
    if tactic_in.opponent is not None:
        record.opponent = tactic_in.opponent
    if tactic_in.formation is not None:
        record.formation = tactic_in.formation
    if tactic_in.notes is not None:
        record.notes = tactic_in.notes
    if tactic_in.secret_lineup is not None:
        record.secret_lineup = encrypt_secret(tactic_in.secret_lineup)
    if tactic_in.status is not None:
        record.status = tactic_in.status
    db.commit()
    db.refresh(record)
    return APIResponse(success=True, message="Tactic updated", data=serialize_tactic(record))


@router.delete("/{tactic_id}", response_model=APIResponse)
def delete_tactic(tactic_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = get_owned_tactic(tactic_id, current_user.id, db)
    db.delete(record)
    db.commit()
    return APIResponse(success=True, message="Tactic deleted", data={"deleted_id": tactic_id})
