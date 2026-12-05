from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Tactic, User
from app.schemas import MessageResponse, TacticCreate, TacticResponse, TacticUpdate
from app.security import decrypt_secret, encrypt_secret, get_current_user

router = APIRouter(prefix="/tactics", tags=["Tactics"])


def serialize_tactic(tactic_record: Tactic) -> TacticResponse:
    decrypted_lineup = decrypt_secret(tactic_record.secret_lineup)
    return TacticResponse(
        id=tactic_record.id,
        title=tactic_record.title,
        opponent=tactic_record.opponent,
        formation=tactic_record.formation,
        notes=tactic_record.notes,
        secret_lineup=decrypted_lineup,
        status=tactic_record.status,
        owner_id=tactic_record.owner_id,
        created_at=tactic_record.created_at,
        updated_at=tactic_record.updated_at,
    )


def get_owned_tactic(tactic_id: int, owner_id: int, db: Session) -> Tactic:
    tactic_record = (
        db.query(Tactic)
        .filter(Tactic.id == tactic_id, Tactic.owner_id == owner_id)
        .first()
    )
    if not tactic_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tactic not found",
        )
    return tactic_record


@router.post("", response_model=TacticResponse, status_code=status.HTTP_201_CREATED)
def create_tactic(
    tactic_in: TacticCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    encrypted_lineup = encrypt_secret(tactic_in.secret_lineup)
    new_tactic = Tactic(
        title=tactic_in.title,
        opponent=tactic_in.opponent,
        formation=tactic_in.formation,
        notes=tactic_in.notes,
        secret_lineup=encrypted_lineup,
        status=tactic_in.status,
        owner_id=current_user.id,
    )
    db.add(new_tactic)
    db.commit()
    db.refresh(new_tactic)
    return serialize_tactic(new_tactic)


@router.get("", response_model=list[TacticResponse])
def list_tactics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tactic_records = (
        db.query(Tactic)
        .filter(Tactic.owner_id == current_user.id)
        .order_by(Tactic.created_at.desc())
        .all()
    )
    serialized_list = []
    for index in range(len(tactic_records)):
        serialized_list.append(serialize_tactic(tactic_records[index]))
    return serialized_list


@router.get("/{tactic_id}", response_model=TacticResponse)
def get_tactic(
    tactic_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tactic_record = get_owned_tactic(tactic_id, current_user.id, db)
    return serialize_tactic(tactic_record)


@router.put("/{tactic_id}", response_model=TacticResponse)
def update_tactic(
    tactic_id: int,
    tactic_in: TacticUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tactic_record = get_owned_tactic(tactic_id, current_user.id, db)

    if tactic_in.title is not None:
        tactic_record.title = tactic_in.title
    if tactic_in.opponent is not None:
        tactic_record.opponent = tactic_in.opponent
    if tactic_in.formation is not None:
        tactic_record.formation = tactic_in.formation
    if tactic_in.notes is not None:
        tactic_record.notes = tactic_in.notes
    if tactic_in.secret_lineup is not None:
        tactic_record.secret_lineup = encrypt_secret(tactic_in.secret_lineup)
    if tactic_in.status is not None:
        tactic_record.status = tactic_in.status

    db.commit()
    db.refresh(tactic_record)
    return serialize_tactic(tactic_record)


@router.delete("/{tactic_id}", response_model=MessageResponse)
def delete_tactic(
    tactic_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tactic_record = get_owned_tactic(tactic_id, current_user.id, db)
    db.delete(tactic_record)
    db.commit()
    return MessageResponse(message="Tactic deleted successfully")