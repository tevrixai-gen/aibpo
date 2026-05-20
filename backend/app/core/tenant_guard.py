class TenantGuard:
    @staticmethod
    def enforce_tenant(resource, tenant_id: str):
        # We handle string/UUID mismatch natively if needed by casting
        if str(resource.company_id) != str(tenant_id):
            raise Exception("Tenant isolation violation detected. Resource does not belong to the active tenant.")
