from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from backend.models import UserRole, MeetingStatus

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    user_id: Optional[int] = None

class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    role: UserRole = UserRole.destinataire

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    model_config = {"from_attributes": True}

class MeetingCreate(BaseModel):
    title: str
    description: Optional[str] = None
    recipient_ids: List[int] = []

class MeetingOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: MeetingStatus
    error_message: Optional[str]
    audio_filename: Optional[str]
    transcription: Optional[str]
    summary: Optional[str]
    action_items: Optional[str]
    decisions: Optional[str]
    organizer: UserOut
    recipients: List[UserOut]
    notification_sent: bool
    created_at: datetime
    updated_at: Optional[datetime]
    model_config = {"from_attributes": True}

class MeetingList(BaseModel):
    id: int
    title: str
    status: MeetingStatus
    audio_filename: Optional[str]
    organizer: UserOut
    created_at: datetime
    model_config = {"from_attributes": True}
