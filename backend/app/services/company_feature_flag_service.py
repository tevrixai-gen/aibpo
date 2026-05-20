# services/company_feature_flag_service.py

from uuid import UUID
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.company_feature_flag import CompanyFeatureFlag


class CompanyFeatureFlagService:

    @staticmethod
    def is_enabled(db: Session, company_id: UUID, feature_name: str) -> bool:
        feature = db.query(CompanyFeatureFlag).filter(
            CompanyFeatureFlag.company_id == company_id,
            CompanyFeatureFlag.feature_name == feature_name
        ).first()
        return feature.is_enabled if feature else False

    @staticmethod
    def get_feature_flags(db: Session, company_id: UUID) -> List[Dict[str, Any]]:
        """
        Step 13: List Feature Flags.
        """
        flags = db.query(CompanyFeatureFlag).filter(CompanyFeatureFlag.company_id == company_id).all()
        return [{"feature_name": f.feature_name, "is_enabled": f.is_enabled} for f in flags]

    @staticmethod
    def set_feature_flag(db: Session, company_id: UUID, feature_name: str, is_enabled: bool) -> bool:
        """
        Step 12: Set Feature Flag.
        """
        flag = db.query(CompanyFeatureFlag).filter(
            CompanyFeatureFlag.company_id == company_id,
            CompanyFeatureFlag.feature_name == feature_name
        ).first()
        
        if not flag:
            flag = CompanyFeatureFlag(company_id=company_id, feature_name=feature_name)
            db.add(flag)
        
        flag.is_enabled = is_enabled
        db.commit()
        return True

    @staticmethod
    def get_feature_flag(db: Session, company_id: UUID, feature_name: str) -> Optional[Dict[str, Any]]:
        """
        Step 36: Get Single Feature Flag.
        """
        flag = db.query(CompanyFeatureFlag).filter(
            CompanyFeatureFlag.company_id == company_id,
            CompanyFeatureFlag.feature_name == feature_name
        ).first()
        if not flag:
            return None
        return {"feature_name": flag.feature_name, "is_enabled": flag.is_enabled}

    @staticmethod
    def remove_feature_flag(db: Session, company_id: UUID, feature_name: str) -> bool:
        """
        Step 37: Remove Feature Flag.
        """
        flag = db.query(CompanyFeatureFlag).filter(
            CompanyFeatureFlag.company_id == company_id,
            CompanyFeatureFlag.feature_name == feature_name
        ).first()
        if flag:
            db.delete(flag)
            db.commit()
            return True
        return False