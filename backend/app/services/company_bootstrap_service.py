# services/company_bootstrap_service.py

from sqlalchemy.orm import Session

from app.models.company import (
    CompanySettings,
    CompanyVoiceSettings,
    CompanyLanguage,
    CompanyWorkingHours
)


class CompanyBootstrapService:

    @staticmethod
    def create_default_company_dependencies(
        db: Session,
        company_id
    ):
        default_settings = CompanySettings(
            company_id=company_id,
            enable_call_recording=True,
            enable_call_transcription=True,
            enable_sentiment_analysis=True,
            enable_human_escalation=True,
            enable_whatsapp_fallback=False,
            enable_sms_fallback=False,
            max_call_duration_seconds=1800,
            idle_timeout_seconds=20,
            retry_attempts=2
        )

        default_voice = CompanyVoiceSettings(
            company_id=company_id,
            voice_provider="elevenlabs",
            voice_name="default-neutral",
            voice_gender="neutral",
            speaking_speed=1,
            pitch_level=1,
            stability=50,
            similarity_boost=50
        )

        default_language = CompanyLanguage(
            company_id=company_id,
            language_code="en",
            language_name="English",
            is_primary=True,
            is_active=True
        )

        working_hours = []

        for day in range(7):
            working_hours.append(
                CompanyWorkingHours(
                    company_id=company_id,
                    day_of_week=day,
                    start_time="09:00:00",
                    end_time="18:00:00",
                    is_open=True
                )
            )

        db.add(default_settings)
        db.add(default_voice)
        db.add(default_language)
        db.add_all(working_hours)
        db.commit()