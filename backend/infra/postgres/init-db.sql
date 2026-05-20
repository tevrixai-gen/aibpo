-- Ensure admin user exists with correct password
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_user WHERE usename = 'admin') THEN
        CREATE USER admin WITH PASSWORD 'password';
    END IF;
END
$$;

-- Ensure database exists
SELECT 'CREATE DATABASE aibpo'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'aibpo')\gexec

-- Grant privileges
ALTER USER admin WITH SUPERUSER;
GRANT ALL PRIVILEGES ON DATABASE aibpo TO admin;
