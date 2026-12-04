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
- [x] Successful new record registrations and edits also write immutable Audit entries containing the record ID only; no Tazkira number or personal details are copied into the log.
- [x] Native Android WebView wrapper (Android 6+) with the existing Firebase backend, file picker, Android runtime camera/microphone prompts, keyboard resize and native Save As handoff.
- [x] Dashboard links and PWA app-shell caching for task/notification, review, documents, and audit history pages.
- [x] Static project validation and JavaScript syntax checking.

## Validation completed

- GitHub Actions run `47275375306` (run #128) completed successfully on commit `fee090d1f45c2e450c23fa3d3582f232e74043e2`: static validation, Firestore + Storage emulator tests, and JavaScript syntax checks all passed.
- Android build run `47274992507` (run #3) completed successfully on commit `79b43448ccc19dcb414afd7dfda4544d1a9c2ed0`; the installable debug APK passed `apksigner` verification and APK ZIP integrity checking. Artifact `15812233701` was downloaded and its SHA-256 verified as `dc031d2c86430c2800edff9eb335753cc759e865eb1de442f76c0674a2343d79`.
- Android package version: `1.0.1`, minimum Android API 23 (Android 6.0), APK size 2,476,846 bytes. It is a debug-signed test build, not a Play Store release.
- Rule-test suites run sequentially to avoid shared emulator test suites racing each other.
- The Android test package is configured to open the PR preview URL `https://deploy-preview-13--sage-lolly-b677c7.netlify.app/`; it is not a production deployment. The preview build itself is separate from Firebase production rules.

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
