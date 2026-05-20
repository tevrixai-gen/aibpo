class RBACService:

    ROLE_PERMISSIONS = {
        "super_admin": ["*"],
        "company_admin": [
            "manage_domains",
            "manage_sip_numbers",
            "view_analytics",
            "manage_users"
        ],
        "support_agent": [
            "view_calls",
            "view_transcripts"
        ]
    }

    @classmethod
    def has_permission(cls, role: str, permission: str):
        permissions = cls.ROLE_PERMISSIONS.get(role, [])

        if "*" in permissions:
            return True

        return permission in permissions