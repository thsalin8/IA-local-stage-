from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import Meeting, MeetingStatus, User, UserRole
from backend.schemas import MeetingCreate, MeetingOut, MeetingList
from backend.auth import get_current_user, require_organizer
from backend.storage import save_audio, delete_audio
from backend.tasks import process_meeting

router = APIRouter(prefix="/api/meetings", tags=["Réunions"])

@router.get("", response_model=list[MeetingList])
def list_meetings(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role == UserRole.admin:
        return db.query(Meeting).order_by(Meeting.created_at.desc()).all()
    elif current_user.role == UserRole.organisateur:
        return db.query(Meeting).filter(Meeting.organizer_id == current_user.id).order_by(Meeting.created_at.desc()).all()
    else:
        return sorted(current_user.meetings_received, key=lambda m: m.created_at, reverse=True)

@router.post("", response_model=MeetingOut, status_code=201)
def create_meeting(data: MeetingCreate, db: Session = Depends(get_db), current_user: User = Depends(require_organizer)):
    recipients = []
    for uid in data.recipient_ids:
        user = db.query(User).filter(User.id == uid).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"Utilisateur {uid} introuvable")
        recipients.append(user)
    meeting = Meeting(title=data.title, description=data.description, organizer_id=current_user.id, recipients=recipients)
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    return meeting

@router.post("/{meeting_id}/upload", response_model=MeetingOut)
async def upload_audio(meeting_id: int, background_tasks: BackgroundTasks, file: UploadFile = File(...), db: Session = Depends(get_db), current_user: User = Depends(require_organizer)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Réunion introuvable")
    if meeting.organizer_id != current_user.id and current_user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="Accès refusé")
    if meeting.status not in (MeetingStatus.uploaded, MeetingStatus.error):
        raise HTTPException(status_code=409, detail=f"Réunion déjà en cours de traitement")
    if meeting.audio_path:
        delete_audio(meeting.audio_path)
    audio_path, original_name = await save_audio(file, meeting_id)
    meeting.audio_path = audio_path
    meeting.audio_filename = original_name
    meeting.status = MeetingStatus.uploaded
    meeting.error_message = None
    db.commit()
    db.refresh(meeting)
    background_tasks.add_task(process_meeting, meeting_id)
    return meeting

@router.get("/{meeting_id}", response_model=MeetingOut)
def get_meeting(meeting_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Réunion introuvable")
    is_organizer = meeting.organizer_id == current_user.id
    is_recipient = current_user in meeting.recipients
    if current_user.role != UserRole.admin and not is_organizer and not is_recipient:
        raise HTTPException(status_code=403, detail="Accès refusé")
    return meeting

@router.delete("/{meeting_id}", status_code=204)
def delete_meeting(meeting_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_organizer)):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Réunion introuvable")
    if meeting.organizer_id != current_user.id and current_user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="Accès refusé")
    if meeting.audio_path:
        delete_audio(meeting.audio_path)
    db.delete(meeting)
    db.commit()
