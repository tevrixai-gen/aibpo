class TenantIsolationError(Exception):
    pass

def validate_tenant(company_id: str, resource_company_id: str):
    if company_id != resource_company_id:
        raise TenantIsolationError("Unauthorized access: Tenant isolation violation")
