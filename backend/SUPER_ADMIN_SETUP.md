# Super Admin Setup & Public Auth Endpoints

## Prerequisites
- Super admin user created in PostgreSQL with credentials:
  - Email: vempallimadhusai@gmail.com
  - Password: Madhu555 (hashed)
  - is_super_admin: true
  - is_active: true

## Public Auth Endpoints (No Headers Required)

### 1. Company Registration
```bash
POST http://localhost:8000/auth/company-register

{
  "company_name": "Tevrix AI Solutions",
  "company_slug": "tevrix-ai",
  "admin_first_name": "Madhu",
  "admin_last_name": "sai",
  "admin_email": "admin@tevrix.ai",
  "admin_password": "Madhu@555",
  "admin_phone": "9440354207"
}
```

### 2. User Login
```bash
POST http://localhost:8000/auth/login

{
  "email": "admin@tevrix.ai",
  "password": "Madhu@555"
}
```

### 3. Super Admin Login
```bash
POST http://localhost:8000/auth/super-admin/login

{
  "email": "vempallimadhusai@gmail.com",
  "password": "Madhu555"
}
```

## V1 Auth Endpoints (Headers Required for Authenticated Users)

### Login with Tenant Headers
```bash
POST http://localhost:8000/api/v1/auth/login
Headers:
  X-Tenant-Id: <tenant-uuid>
  X-Company-Id: <company-uuid>

{
  "email": "admin@tevrix.ai",
  "password": "Madhu@555"
}
```

### Company Registration (V1)
```bash
POST http://localhost:8000/api/v1/auth/register
Headers:
  X-Tenant-Id: <tenant-uuid>
  X-Company-Id: <company-uuid>

{
  "company_name": "Tevrix AI Solutions",
  "admin_first_name": "Madhu",
  "admin_email": "admin@tevrix.ai",
  "admin_password": "Madhu@555",
  "admin_phone": "9440354207"
}
```

## Super Admin Endpoints (Full System Access)

After logging in as super admin, use the access_token in Authorization header:

```bash
GET http://localhost:8000/api/v1/dashboard/super-admin/system-info
Authorization: Bearer <access_token>
```

---

## Architecture Overview

### FAANG-Level Design:
1. **Public Routes**: `/auth/*` - No tenant headers required for initial setup
2. **Protected Routes**: `/api/v1/*` - Require X-Tenant-Id and X-Company-Id headers
3. **Super Admin**: Full system access across all tenants
4. **Middleware Stack**: Optimized for performance with early fail-fast

### Security Layers:
- Rate limiting
- Kill switch protection
- Tenant validation
- Company context
- Audit logging

---

## Testing Commands

### Test Company Registration
```powershell
$body = @{
    company_name = "Tevrix AI Solutions"
    company_slug = "tevrix-ai"
    admin_first_name = "Madhu"
    admin_last_name = "sai"
    admin_email = "admin@tevrix.ai"
    admin_password = "Madhu@555"
    admin_phone = "9440354207"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/auth/company-register" -Method POST -ContentType "application/json" -Body $body
```

### Test Login
```powershell
$body = @{email="admin@tevrix.ai"; password="Madhu@555"} | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8000/auth/login" -Method POST -ContentType "application/json" -Body $body
```

### Test Super Admin Login
```powershell
$body = @{email="vempallimadhusai@gmail.com"; password="Madhu555"} | ConvertTo-Json
$response = Invoke-RestMethod -Uri "http://localhost:8000/auth/super-admin/login" -Method POST -ContentType "application/json" -Body $body
$token = $response.data.access_token
```

### Test Super Admin Access
```powershell
$headers = @{Authorization="Bearer $token"}
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/dashboard/super-admin/system-info" -Method GET -Headers $headers
```

---

## Setup Complete! ✅

The system now supports:
- **Public registration** without headers
- **Public login** without headers
- **Super admin access** with full system permissions
- **Multi-tenant architecture** with proper header validation
- **FAANG-level security** and performance optimizations