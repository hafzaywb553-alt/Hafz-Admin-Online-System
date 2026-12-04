# Modern Dark Enterprise modernization

## Approved direction
- Visual design: Modern Dark Enterprise.
- Deliver the full modernization in safe, reviewable phases.
- Preserve the current application, Firebase project, accounts, records, routes, and existing schema semantics.
- Do not expose AI provider secrets in browser code or send raw identity records to an AI provider by default.

## Implemented on this feature branch

- [x] Dedicated branch and CI baseline. Production `main` remains unchanged.
- [x] Modern Dark UI foundation on eight core pages, with a dark default for new/unconfigured settings while respecting stored preferences.
- [x] Reports: category/province distribution bars and a localized 12-calendar-month registration trend using already-loaded records.
- [x] Duplicate protection: transactional reservations for form and Tazkira numbers.
- [x] Duplicate advisory: compare normalized first name, father name, and grandfather name; operator can cancel or deliberately continue.
- [x] Task and personal in-app notification center. Task creation and notification are written in one batch; users are restricted to their own assigned tasks and notifications.
- [x] Record review workflow: new and edited records create a pending review request in the same transaction as the record write; a prior pending request is marked superseded on resubmission.
- [x] Review console: Super Admin can approve or reject; rejection requires a reason; decision metadata is written to the review request and current record in one transaction.
- [x] Append-only review event history.
- [x] Document center for PDF, Word, Excel, and common image types; 20 MB file limit, private Storage paths, Firestore metadata, admin-only read/upload and Super Admin deletion.
- [x] Firestore and Storage rules are included, plus emulator test suites for task/notification/review permissions, document Storage permissions, and per-account permission enforcement.
- [x] Expanded per-account permission editor and server-side grants for records, reports, settings, form field configuration, presence, tasks, notifications, documents, reviews, audit history, comments, daily content, and user administration.
- [x] Protected routes for records, reports, settings, workbench, review, documents, and user administration.
- [x] Audit history reader with filtering, limited to the latest 100 real audit entries and protected by auditRead.
- [x] Native Android WebView wrapper (Android 6+) with the existing Firebase backend, file picker, Android runtime camera/microphone prompts, keyboard resize and native Save As handoff.
- [x] Dashboard links and PWA app-shell caching for task/notification, review, and documents pages.
- [x] Static project validation and JavaScript syntax checking.

## Validation completed

- GitHub Actions run `47269751752` (run #105) completed successfully on commit `8850ee25f8e0bbff23eb22d0f1eaad57c14b6ab2`: static validation, Firestore + Storage emulator tests, and JavaScript syntax checks all passed.
- Rule-test suites run sequentially to avoid shared emulator test suites racing each other.
- The PR preview URL is `https://deploy-preview-13--sage-lolly-b677c7.netlify.app`; preview status must be checked again for each new commit. It is not a production deployment.

## Remaining work — not yet complete

- [ ] Complete route-by-route permission audit for remaining legacy workflows, including any direct page/module actions not yet represented in the new grant catalogue; confirm no legacy screen relies only on hidden buttons.
- [ ] Full-database backup and tested restore. Existing CSV/JSON report export is not a database backup. A trusted server-side Admin SDK backup service and secure restore drill are required.
- [ ] Full offline write queue, retry policy, idempotency, and conflict resolution. Firestore persistent local cache is already enabled, but transaction-based registration still requires connectivity.
- [ ] AI-generated reports. This requires a server-side AI endpoint and securely configured provider secret; no API key is placed in the client.
- [ ] Real-device Android visual and functional review, including RTL, keyboard behavior, upload, native file save, navigation, and legacy workflows. CI builds and verifies the APK, but no physical-device test has been claimed.
- [ ] Production deployment of the reviewed Firestore/Storage Rules and app code, only after a controlled release and restore plan. Production remains unchanged.

## Important behavior and release notes

- The review module records pending/approved/rejected decisions and audit history. It has not yet been wired as a global publication gate for every existing reader/search/report route; existing records and role visibility behavior remain compatible.
- The document UI and rules are present on this branch, but file upload will not work in production until the matching Storage Rules are reviewed and deployed.
- No production Firebase data, production rules, or hosting deployment has been changed. The PR remains a draft pending remaining work and real-device verification.
