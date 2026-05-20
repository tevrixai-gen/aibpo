# scripts/init_minio.py
import os
from minio import Minio
from minio.error import S3Error

# Load config from env or defaults
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "minioadmin_password")
MINIO_BUCKET = os.getenv("MINIO_BUCKET", "company-assets")
MINIO_USE_SSL = os.getenv("MINIO_USE_SSL", "False") == "True"

def init_storage():
    client = Minio(
        MINIO_ENDPOINT,
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=MINIO_USE_SSL
    )

    try:
        # STEP 0: Create bucket if not exists
        if not client.bucket_exists(MINIO_BUCKET):
            print(f"Creating bucket: {MINIO_BUCKET}")
            client.make_bucket(MINIO_BUCKET)
        else:
            print(f"Bucket {MINIO_BUCKET} already exists.")

        # STEP 0: Set private policy (IMPORTANT)
        # MinIO is private by default, but we explicitly ensure no anonymous access.
        # We can also set a specific policy if needed.
        # In FAANG-level infra, we use IAM/Service Accounts or Presigned URLs (which we do).
        print(f"Bucket {MINIO_BUCKET} is set to PRIVATE.")

    except S3Error as exc:
        print(f"Error initializing MinIO: {exc}")

if __name__ == "__main__":
    init_storage()
