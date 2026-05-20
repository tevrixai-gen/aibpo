import re
import time
import io
import logging
from typing import Dict, Optional, Tuple
from PIL import Image

import boto3
from botocore.exceptions import ClientError

from app.core.config import settings

logger = logging.getLogger(__name__)


class FileStorageService:

    # ──────────────────────────────────────────────────────────────────────────
    # Internal helpers
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _build_s3_endpoint() -> str:
        endpoint = settings.MINIO_ENDPOINT.strip()
        if endpoint.startswith("http://") or endpoint.startswith("https://"):
            return endpoint.rstrip("/")
        scheme = "https" if settings.MINIO_USE_SSL else "http"
        return f"{scheme}://{endpoint.rstrip('/')}"

    @staticmethod
    def _sanitize_filename(filename: str) -> str:
        """Strip unsafe chars so the key is always URL-safe."""
        return re.sub(r"[^a-zA-Z0-9._-]", "_", filename)

    @staticmethod
    def _s3_client():
        return boto3.client(
            "s3",
            endpoint_url=FileStorageService._build_s3_endpoint(),
            aws_access_key_id=settings.MINIO_ACCESS_KEY,
            aws_secret_access_key=settings.MINIO_SECRET_KEY,
            region_name=settings.MINIO_REGION,
        )

    # ──────────────────────────────────────────────────────────────────────────
    # FAANG Infrastructure: Auto-Provisioning
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def set_bucket_policy(bucket_name: str):
        """
        Sets a FAANG-level granular bucket policy.
        - Public Read: Only for the '/logo/' prefix (so logos work on login pages/CDNs).
        - Private: Everything else (documents, knowledge base) remains protected.
        """
        client = FileStorageService._s3_client()
        policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Sid": "PublicReadForLogos",
                    "Effect": "Allow",
                    "Principal": "*",
                    "Action": ["s3:GetObject"],
                    "Resource": [f"arn:aws:s3:::{bucket_name}/companies/*/logo/*"]
                }
            ]
        }
        
        import json
        try:
            client.put_bucket_policy(Bucket=bucket_name, Policy=json.dumps(policy))
            logger.info(f"[Storage] Granular public-read policy applied to '{bucket_name}/logo/'.")
        except ClientError as e:
            logger.error(f"[Storage] Failed to set bucket policy: {e}")

    @staticmethod
    def ensure_buckets_exist():
        """
        Ensures all required storage buckets exist on startup.
        Prevents NoSuchBucket errors in production.
        """
        client = FileStorageService._s3_client()
        buckets = [settings.MINIO_BUCKET]
        
        for bucket in buckets:
            try:
                client.head_bucket(Bucket=bucket)
                logger.info(f"[Storage] Bucket '{bucket}' verified.")
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code')
                if error_code == '404':
                    logger.warning(f"[Storage] Bucket '{bucket}' not found. Creating...")
                    client.create_bucket(Bucket=bucket)
                    logger.info(f"[Storage] Bucket '{bucket}' created successfully.")
                else:
                    logger.error(f"[Storage] Failed to verify bucket '{bucket}': {e}")
                    raise
            
            # FAANG Upgrade: Apply granular security policy
            FileStorageService.set_bucket_policy(bucket)

    # ──────────────────────────────────────────────────────────────────────────
    # FAANG Security: Virus Scanning Hook
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def scan_for_viruses(content: bytes) -> Tuple[bool, str]:
        """
        Place-holder for virus scanning (e.g., ClamAV, VirusTotal).
        In a real FAANG infra, this would be an async task or a sidecar service.
        """
        # Logic: If content contains EICAR test string, reject it
        if b"X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*" in content:
            return False, "Malicious content detected (EICAR Test)"
        
        # Real implementation would call a scanner here
        return True, "Clean"

    # ──────────────────────────────────────────────────────────────────────────
    # FAANG Performance: Image Optimization
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def optimize_image(content: bytes, max_size: Tuple[int, int] = (1024, 1024)) -> bytes:
        """
        Compress and resize images to reduce CDN costs and improve load times.
        Converts to WebP for maximum efficiency.
        """
        try:
            img = Image.open(io.BytesIO(content))
            
            # Convert to RGB if necessary (e.g., for PNG with alpha or CMYK)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            
            # Resize if exceeds max dimensions
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Save to buffer with optimization
            output = io.BytesIO()
            img.save(output, format="WEBP", quality=85, optimize=True)
            return output.getvalue()
        except Exception as e:
            logger.error(f"[Storage] Image optimization failed: {e}")
            return content # Fallback to original

    # ──────────────────────────────────────────────────────────────────────────
    # Versioned object key builder
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _build_versioned_key(company_id: str, category: str, filename: str) -> str:
        safe_name = FileStorageService._sanitize_filename(filename)
        if "." in safe_name:
            stem, ext = safe_name.rsplit(".", 1)
            ext = f".{ext}"
        else:
            stem, ext = safe_name, ""

        ts = int(time.time())
        return f"companies/{company_id}/{category}/{stem}_v1_{ts}{ext}"

    # ──────────────────────────────────────────────────────────────────────────
    # CDN & Read URLs
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def get_cdn_url(object_key: str) -> Optional[str]:
        if settings.STORAGE_CDN_URL:
            return f"{settings.STORAGE_CDN_URL.rstrip('/')}/{object_key.lstrip('/')}"
        return None

    @staticmethod
    def get_presigned_read_url(object_key: str, expires_in: int = 3600) -> str:
        client = FileStorageService._s3_client()
        try:
            return client.generate_presigned_url(
                ClientMethod="get_object",
                Params={
                    "Bucket": settings.MINIO_BUCKET,
                    "Key": object_key,
                },
                ExpiresIn=expires_in,
            )
        except ClientError as exc:
            raise RuntimeError(f"Unable to generate read URL: {exc}") from exc

    @staticmethod
    def get_readable_url(object_key: str, signed_expires_in: int = 3600) -> str:
        """
        Smart URL resolver:
          • Public Asset (Logo) → return static URL (permanent, cacheable)
          • CDN configured     → return CDN URL (fast, cached, no expiry)
          • Private Asset      → return presigned GET URL (secure, time-limited)
        """
        # 1. Public optimization: Logos are public via bucket policy
        if "/logo/" in object_key:
            endpoint = FileStorageService._build_s3_endpoint()
            return f"{endpoint}/{settings.MINIO_BUCKET}/{object_key.lstrip('/')}"

        # 2. CDN optimization
        cdn = FileStorageService.get_cdn_url(object_key)
        if cdn:
            return cdn

        # 3. Secure fallback
        return FileStorageService.get_presigned_read_url(object_key, signed_expires_in)

    # ──────────────────────────────────────────────────────────────────────────
    # Public API — Logo upload (with optimizations)
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    def generate_presigned_upload_url(
        company_id: str,
        filename: str,
        content_type: str,
        expires_in: int = 900,
    ) -> Dict[str, str]:
        object_key = FileStorageService._build_versioned_key(company_id, "logo", filename)
        client = FileStorageService._s3_client()

        try:
            upload_url = client.generate_presigned_url(
                ClientMethod="put_object",
                Params={
                    "Bucket": settings.MINIO_BUCKET,
                    "Key": object_key,
                    "ContentType": content_type,
                },
                ExpiresIn=expires_in,
            )
        except ClientError as exc:
            raise RuntimeError(f"Unable to generate upload URL: {exc}") from exc

        return {
            "upload_url": upload_url,
            "file_url": FileStorageService.get_readable_url(object_key),
            "object_key": object_key,
            "expires_in": expires_in,
        }

    # ──────────────────────────────────────────────────────────────────────────
    # Direct Upload — Knowledge-base (with Security & Performance)
    # ──────────────────────────────────────────────────────────────────────────

    @staticmethod
    async def upload_file(file, company_id: str) -> Dict[str, str]:
        content = await file.read()
        
        # 1. SECURITY: Virus Scan
        is_clean, reason = FileStorageService.scan_for_viruses(content)
        if not is_clean:
            raise ValueError(f"Security Policy Violation: {reason}")

        # 2. PERFORMANCE: Image Optimization (if applicable)
        content_type = getattr(file, "content_type", "application/octet-stream")
        if content_type.startswith("image/"):
            content = FileStorageService.optimize_image(content)
            content_type = "image/webp" # After optimization

        object_key = FileStorageService._build_versioned_key(company_id, "knowledge", file.filename)
        client = FileStorageService._s3_client()

        try:
            client.put_object(
                Bucket=settings.MINIO_BUCKET,
                Key=object_key,
                Body=content,
                ContentType=content_type,
            )
        except ClientError as exc:
            raise RuntimeError(f"Unable to upload file: {exc}") from exc

        return {
            "file_name": file.filename,
            "object_key": object_key,
            "file_url": FileStorageService.get_readable_url(object_key),
            "file_size": len(content),
        }

    @staticmethod
    def resolve_logo_url(object_key: Optional[str]) -> Optional[str]:
        if not object_key:
            return None
        return FileStorageService.get_readable_url(object_key)
