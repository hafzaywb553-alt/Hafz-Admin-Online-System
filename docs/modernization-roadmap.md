# Modern Dark Enterprise modernization

## User-approved direction
- Visual direction: Modern Dark Enterprise.
- Scope: all planned modernization areas, delivered in phases.
- AI reporting: included.
- Compatibility constraint: preserve the existing application, Firebase project, accounts, records, and routes.

## Current project baseline
The repository already includes dashboard, registration, search, formic, reports, admin, settings, Firebase authentication/Firestore, a PWA service worker, local Firestore cache, audit logging, language/direction settings, and CSV/JSON report export.

## Implementation rules
1. Work on `modern-dark-enterprise-foundation`; do not make experimental edits on `main`.
2. Do not rename or delete existing Firestore collections or change current record schemas without a reviewed migration plan.
3. Keep Firestore rules default-deny. Every new collection requires least-privilege rules and tests.
4. Keep AI behind a trusted server-side boundary. Do not expose model API keys in browser code or send raw sensitive records to an AI provider by default.
5. Additive changes first; schema migrations must be reversible and tested against a copy.
6. Deploy to a preview/test environment before any production deployment.
7. Verify Android/mobile, RTL/LTR, keyboard focus, offline behavior, and legacy workflows before release.

## Roadmap
1. Repository baseline, branch, and validation workflow.
2. Dark UI layer and responsive design system.
3. Analytics dashboard with live Firestore-derived data and bounded reads.
4. Form review/approval workflow and immutable decision history.
5. Duplicate detection and data-quality review.
6. Notification center and task inbox.
7. Fine-grained permissions, session controls, and security monitoring.
8. Document center with Storage rules and metadata.
9. Backup/restore design, restore drills, and operational controls.
10. Offline queue/sync with conflict handling and idempotency.
11. AI reports using aggregated/authorized data and structured outputs.
12. End-to-end tests, security review, preview deployment, and release.

## Foundation status
- [x] Create a dedicated branch from current `main`.
- [x] Add the optional modern dark stylesheet to core application pages.
- [x] Set dark as the default for new/unconfigured settings; existing saved preferences remain respected.
- [x] Add static validation and JavaScript syntax checks.
- [x] Run CI and inspect results for the foundation commit (successful GitHub Actions run).
- [ ] Complete visual review on Android and desktop.
- [x] Add category and province distribution charts using already-loaded records.
- [x] Add a localized twelve-month registration trend chart using already-loaded `createdAt` values.
- [ ] Implement the remaining functional modules in the order above.

## Important scope note
This branch is the start of the implementation, not a declaration that all roadmap features are already complete. Production data and credentials are not modified by this foundation change.
