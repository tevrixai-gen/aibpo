from app.models.roles import ROLES

def has_permission(role: str, action: str) -> bool:
    role_actions = ROLES.get(role, [])
    if "all" in role_actions:
        return True
    return action in role_actions
