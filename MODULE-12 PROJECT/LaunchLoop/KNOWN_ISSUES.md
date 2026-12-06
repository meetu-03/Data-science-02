# Known issues and verification limits

1. Local development uses SQLite and local file storage by default. Production must set `DATABASE_URL`, `STORAGE_BACKEND=s3`, `S3_BUCKET`, AWS credentials and a strong `LAUNCHLOOP_SECRET`.
2. Password-reset tokens are returned as `dev_token` only when `ENVIRONMENT` is not `production`; a real email provider still needs to be connected for production delivery.
3. The migration is a metadata-backed baseline. Future schema changes should be generated as incremental Alembic revisions rather than editing the baseline.
4. Automated checks cover API workflows and production builds. A browser session could not be cross-checked from the isolated command runner in this workspace, so deployed visual/manual QA remains an explicit release gate.
5. The current test suite has one harmless Starlette/TestClient deprecation warning; it does not fail the suite and is isolated to the test dependency layer.
