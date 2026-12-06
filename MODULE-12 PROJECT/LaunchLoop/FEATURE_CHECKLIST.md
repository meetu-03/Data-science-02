# LaunchLoop feature checklist

## Verified in the current workspace

- [x] React/Vite responsive public experience with original LaunchLoop identity
- [x] Student, mentor, recruiter and admin route surfaces
- [x] JWT access/refresh authentication with Argon2 password hashing
- [x] Forgot/reset password flow with one-time expiring tokens
- [x] Role-aware permissions and admin bootstrap configuration
- [x] Complete seeded 27-course computer science catalog
- [x] Course modules, lessons, enrollment and lesson completion across all seeded courses
- [x] Lesson reading content, saved reflections and reflection-gated completion
- [x] Student analytics endpoint and project start/milestone progress workflow
- [x] Original multi-type question bank and assessment scoring
- [x] Original assessment seed content available for all 27 seeded courses
- [x] Timed assessment attempts with autosave, expiration and result explanations
- [x] Randomized assessment question order with stable answer IDs on resume
- [x] Normalized assessment answers/results with weak-topic and skill-wise breakdown persistence
- [x] Mentor availability, slot booking, cancellation, notes and feedback APIs
- [x] Mentor identity-linked profile with editable expertise, bio and experience
- [x] Student profile/education, skill levels and recruiter company profile workflows
- [x] Recruiter company profile UI with backend save/update workflow
- [x] Company verification gate before recruiter internship publishing
- [x] Portfolio builder, resume validation/storage, notifications and applications
- [x] Recruiter internship publishing, candidate search, shortlists and pipeline status updates
- [x] Admin question/user controls and audit log endpoint
- [x] Admin mentor/company verification and CSV user export endpoints
- [x] Admin verification UI for mentor and company trust controls
- [x] SQLite local persistence, Alembic baseline, MySQL/PostgreSQL URL support
- [x] Local resume storage with optional S3 adapter
- [x] Render and Vercel deployment configuration
- [x] Frontend build/tests, backend pytest suite and migration checks

## Still requiring production-environment verification

- [ ] Browser-level smoke test against a running deployed frontend/API
- [ ] Managed MySQL/PostgreSQL migration run against a real service
- [ ] S3 upload/download test with production IAM credentials
- [ ] Real email provider integration for password-reset delivery
- [ ] Load testing, external rate limiting and observability configuration
