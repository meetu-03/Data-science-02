"""Validate required LaunchLoop production configuration without printing secrets."""
import os
import sys


def main() -> int:
    required = {
        "LAUNCHLOOP_SECRET": "JWT signing secret",
        "CORS_ORIGINS": "frontend origin allowlist",
        "DATABASE_URL": "managed database URL",
        "S3_BUCKET": "resume object storage bucket",
        "AWS_REGION": "object storage region",
        "SMTP_HOST": "password-reset mail host",
        "SMTP_FROM": "password-reset sender",
    }
    missing = [key for key in required if not os.getenv(key, "").strip()]
    secret = os.getenv("LAUNCHLOOP_SECRET", "")
    weak = not secret or secret in {"local-only-change-me", "replace-with-a-long-random-secret"} or len(secret) < 32
    if weak:
        print("FAIL LAUNCHLOOP_SECRET must be a strong random value of at least 32 characters.")
    for key in missing:
        print(f"MISSING {key}: {required[key]}")
    if missing or weak:
        return 1
    print("LaunchLoop production configuration is present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
