from fastapi import HTTPException


def check_permission(user_permissions: list, required_permission: str):
    if required_permission not in user_permissions:
        raise HTTPException(status_code=403, detail="Permission denied")