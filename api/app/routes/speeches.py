from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select
from typing import List, Optional
import uuid

from app.db import get_session
from app.models.speech import Speech, SpeechCreate, SpeechRead
from app.models.event import Event
from app.models.person import Person
from app.dependencies.auth import require_permission, get_current_user_optional
from app.models.user import Permission, User

router = APIRouter(prefix="/speeches", tags=["Speeches"])


@router.get("/", response_model=List[SpeechRead])
def read_speeches(
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    event_id: Optional[str] = None,
    speaker_id: Optional[str] = None,
    speech_type: Optional[str] = Query(default=None, alias="type"),
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    statement = select(Speech)
    if event_id:
        statement = statement.where(Speech.event_id == event_id)
    if speaker_id:
        statement = statement.where(Speech.speaker_id == speaker_id)
    if speech_type:
        statement = statement.where(Speech.type == speech_type)
    statement = statement.offset(offset).limit(limit)
    return session.exec(statement).all()


@router.get("/{speech_id}", response_model=SpeechRead)
def read_speech(
    speech_id: str,
    session: Session = Depends(get_session),
    current_user: User | None = Depends(get_current_user_optional)
):
    speech = session.get(Speech, speech_id)
    if not speech:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Speech with ID '{speech_id}' not found"
        )
    return speech


@router.post("/", response_model=SpeechRead, status_code=status.HTTP_201_CREATED)
def create_speech(
    speech: SpeechCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.CREATE))
):
    if speech.event_id:
        event = session.get(Event, speech.event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Event with ID '{speech.event_id}' does not exist"
            )
    if speech.speaker_id:
        speaker = session.get(Person, speech.speaker_id)
        if not speaker:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Person with ID '{speech.speaker_id}' does not exist"
            )

    db_speech = Speech.model_validate(speech)
    if not db_speech.id:
        db_speech.id = f"sp-{uuid.uuid4().hex[:12]}"

    session.add(db_speech)
    session.commit()
    session.refresh(db_speech)
    return db_speech


@router.put("/{speech_id}", response_model=SpeechRead)
def update_speech(
    speech_id: str,
    speech_data: SpeechCreate,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.UPDATE))
):
    db_speech = session.get(Speech, speech_id)
    if not db_speech:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Speech with ID '{speech_id}' not found"
        )

    update_data = speech_data.model_dump(exclude={"id"})
    for key, value in update_data.items():
        setattr(db_speech, key, value)

    session.add(db_speech)
    session.commit()
    session.refresh(db_speech)
    return db_speech


@router.delete("/{speech_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_speech(
    speech_id: str,
    session: Session = Depends(get_session),
    _user = Depends(require_permission(Permission.DELETE))
):
    db_speech = session.get(Speech, speech_id)
    if not db_speech:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Speech with ID '{speech_id}' not found"
        )
    session.delete(db_speech)
    session.commit()
    return None
