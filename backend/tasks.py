import json
import asyncio
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend.models import Meeting, MeetingStatus
from backend.routers.transcription import transcribe_audio
from backend.routers.summary import generate_summary, extract_action_items, extract_decisions
from backend.routers.notifications import send_meeting_notification
from backend.storage import get_transcription_path

def _update_status(db: Session, meeting_id: int, status: MeetingStatus, error: str = None):
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if meeting:
        meeting.status = status
        if error:
            meeting.error_message = error
        db.commit()

async def process_meeting(meeting_id: int):
    db = SessionLocal()
    try:
        meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        if not meeting or not meeting.audio_path:
            return

        _update_status(db, meeting_id, MeetingStatus.transcribing)
        print(f"[Task {meeting_id}] Transcription en cours...")
        try:
            transcription = await asyncio.get_event_loop().run_in_executor(None, transcribe_audio, meeting.audio_path)
        except Exception as e:
            _update_status(db, meeting_id, MeetingStatus.error, f"Transcription échouée : {e}")
            return

        meeting.transcription = transcription
        get_transcription_path(meeting_id).write_text(transcription, encoding="utf-8")
        db.commit()
        print(f"[Task {meeting_id}] Transcription terminée ({len(transcription)} caractères)")

        _update_status(db, meeting_id, MeetingStatus.summarizing)
        print(f"[Task {meeting_id}] Résumé en cours...")
        try:
            summary, actions, decisions = await asyncio.gather(
                generate_summary(transcription),
                extract_action_items(transcription),
                extract_decisions(transcription),
            )
        except Exception as e:
            _update_status(db, meeting_id, MeetingStatus.error, f"Résumé échoué : {e}")
            return

        meeting.summary = summary
        meeting.action_items = json.dumps(actions, ensure_ascii=False)
        meeting.decisions = json.dumps(decisions, ensure_ascii=False)
        db.commit()
        print(f"[Task {meeting_id}] Résumé prêt.")

        try:
            db.refresh(meeting)
            await send_meeting_notification(meeting)
            meeting.notification_sent = True
            db.commit()
            print(f"[Task {meeting_id}] Notifications envoyées.")
        except Exception as e:
            print(f"[Task {meeting_id}] Avertissement email : {e}")

        _update_status(db, meeting_id, MeetingStatus.done)
        print(f"[Task {meeting_id}] Pipeline terminé.")

    except Exception as e:
        _update_status(db, meeting_id, MeetingStatus.error, str(e))
        print(f"[Task {meeting_id}] Erreur : {e}")
    finally:
        db.close()
