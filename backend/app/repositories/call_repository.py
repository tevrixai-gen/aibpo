# app/repositories/call_repository.py

from sqlalchemy.orm import Session
from app.models.call import Call
from app.models.call_log import CallLog
from app.models.call_recording import CallRecording
from app.models.call_transcript import CallTranscript


class CallRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_call(self, payload: dict):
        call = Call(**payload)
        self.db.add(call)
        self.db.commit()
        self.db.refresh(call)
        return call

    def create_call_log(self, payload: dict):
        log = CallLog(**payload)
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def create_recording(self, payload: dict):
        recording = CallRecording(**payload)
        self.db.add(recording)
        self.db.commit()
        self.db.refresh(recording)
        return recording

    def create_transcript(self, payload: dict):
        transcript = CallTranscript(**payload)
        self.db.add(transcript)
        self.db.commit()
        self.db.refresh(transcript)
        return transcript