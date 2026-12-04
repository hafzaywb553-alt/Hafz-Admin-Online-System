from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "dashboard.html",
    "admin.html",
    "reports.html",
    "formic.html",
    "register.html",
    "search.html",
    "settings.html",
    "workbench.html",
    "review.html",
    "documents.html",
    "audit.html",
]

def fail(message: str) -> None:
    print(f"ERROR: {message}")
    sys.exit(1)

css = ROOT / "modern-dark.css"
if not css.is_file():
    fail("modern-dark.css is missing")

css_text = css.read_text(encoding="utf-8")
if 'html[data-theme="dark"]' not in css_text:
    fail("Dark theme CSS scope is missing")
if "prefers-reduced-motion" not in css_text:
    fail("Reduced-motion accessibility rule is missing")

for page_name in PAGES:
    page = ROOT / page_name
    if not page.is_file():
        fail(f"Expected application page is missing: {page_name}")
    content = page.read_text(encoding="utf-8")
    if 'href="./modern-dark.css"' not in content:
        fail(f"{page_name} does not load modern-dark.css")
    if content.lower().count("</head>") != 1:
        fail(f"{page_name} must contain exactly one closing head tag")

reports_html = (ROOT / "reports.html").read_text(encoding="utf-8")
reports_js = (ROOT / "reports.js").read_text(encoding="utf-8")
for chart_id in ["categoryChart", "provinceChart", "monthlyTrendChart"]:
    if f'id="{chart_id}"' not in reports_html:
        fail(f"Missing report chart container: {chart_id}")
if "function renderDistributionBars(" not in reports_js:
    fail("Data-driven report chart renderer is missing")
if "function renderMonthlyTrend()" not in reports_js:
    fail("Twelve-month registration trend renderer is missing")

workbench_js = (ROOT / "workbench.js").read_text(encoding="utf-8")

register_js = (ROOT / "register.js").read_text(encoding="utf-8")
if "findPossibleNameDuplicates(" not in register_js:
    fail("Advisory name-based duplicate detection is missing")
if "UNIQUE_NUMBERS_COLLECTION" not in register_js:
    fail("Transactional unique-number protection is missing")

rules_test = ROOT / "tests" / "firestore-rules.test.js"
if not rules_test.is_file():
    fail("Firestore emulator rules tests are missing")
rules_test_text = rules_test.read_text(encoding="utf-8")
for test_marker in [
    "Assigned member can list own tasks",
    "A different member cannot read",
    "Member can read and mark only their own notification",
    "Normal member cannot create workflow tasks",
    "Admin can submit a pending review but cannot approve it",
    "Only Super Admin can decide a review",
    "A regular member cannot read or create review requests",
]:
    if test_marker not in rules_test_text:
        fail(f"Missing Firestore permission test: {test_marker}")

if "workflow_tasks" not in workbench_js or "notifications" not in workbench_js:
    fail("Task and notification module is incomplete")

documents_js = (ROOT / "documents.js").read_text(encoding="utf-8")
if "uploadBytes(" not in documents_js or "getBytes(" not in documents_js:
    fail("Documents must use authenticated upload and download calls")
if "getDownloadURL" in documents_js:
    fail("Private document reader must not mint long-lived download token URLs")
    fail("Firebase Storage document upload/download module is incomplete")
if "MAX_BYTES" not in documents_js or "ALLOWED_TYPES" not in documents_js:
    fail("Document upload size/type validation is missing")

review_js = (ROOT / "review.js").read_text(encoding="utf-8")
if "record_reviews" not in review_js or "record_review_events" not in review_js:
    fail("Record review center is missing review requests or decision history")
if "runTransaction(db" not in review_js or "reviewedAt" not in review_js:
    fail("Review decisions must be committed atomically with the source record")
if "listenAuth(" not in workbench_js or "writeBatch(db)" not in workbench_js:
    fail("Task module must use authenticated atomic task/notification writes")

rules_text = (ROOT / "firestore.rules").read_text(encoding="utf-8")
for marker in [
    "match /workflow_tasks/{taskId}",
    "match /notifications/{notificationId}",
    "match /record_reviews/{reviewId}",
    "match /record_review_events/{eventId}",
    "match /documents/{documentId}",
    'resource.data.assignedTo == request.auth.uid',
    'resource.data.targetUid == request.auth.uid',
]:
    if marker not in rules_text:
        fail(f"Missing least-privilege workflow rule: {marker}")

dashboard = (ROOT / "dashboard.html").read_text(encoding="utf-8")
dashboard_js = (ROOT / "dashboard.js").read_text(encoding="utf-8")
if 'id="workbenchMenuBtn"' not in dashboard:
    fail("Dashboard workbench navigation button is missing")
if 'id="reviewMenuBtn"' not in dashboard:
    fail("Dashboard review navigation button is missing")
if 'id="documentsMenuBtn"' not in dashboard:
    fail("Dashboard documents navigation button is missing")
if 'id="auditMenuBtn"' not in dashboard or '"./audit.html"' not in dashboard_js:
    fail("Dashboard audit-history navigation is missing")
audit_html = (ROOT / "audit.html").read_text(encoding="utf-8")
audit_js = (ROOT / "audit-viewer.js").read_text(encoding="utf-8")
if 'data-required-permission="auditRead"' not in audit_html or 'src="./route-guard.js"' not in audit_html:
    fail("Audit history route protection is missing")
if 'collection(db, "audit")' not in audit_js or 'orderBy("time", "desc")' not in audit_js:
    fail("Audit history must read the real audit collection ordered by time")
if '"./workbench.html"' not in dashboard_js:
    fail("Dashboard workbench navigation route is missing")

service_worker = (ROOT / "sw.js").read_text(encoding="utf-8")
if '"./workbench.html"' not in service_worker or '"./workbench.js"' not in service_worker:
    fail("PWA app shell does not include the workbench")
if '"./review.html"' not in service_worker or '"./review.js"' not in service_worker:
    fail("PWA app shell does not include the review center")
if '"./documents.html"' not in service_worker or '"./documents.js"' not in service_worker:
    fail("PWA app shell does not include the document center")
if '"./audit.html"' not in service_worker or '"./audit-viewer.js"' not in service_worker:
    fail("PWA app shell does not include audit history")

storage_rules = (ROOT / "storage.rules").read_text(encoding="utf-8")
for marker in ["match /documents/{uploaderUid}/{fileId}", "request.resource.size <= 20 * 1024 * 1024", "function canDeleteDocuments()", "allow delete: if canDeleteDocuments()"]:
    if marker not in storage_rules:
        fail(f"Missing restrictive Storage rule: {marker}")
storage_tests = ROOT / "tests" / "storage-rules.test.js"
if not storage_tests.is_file():
    fail("Storage emulator security tests are missing")

permissions_js = (ROOT / "users.js").read_text(encoding="utf-8")
for permission in ["recordsRead", "recordsCreate", "recordsUpdate", "tasksAssign", "documentsRead", "documentsUpload", "reviewsView", "reviewsSubmit"]:
    if permission not in permissions_js or permission not in rules_text:
        fail(f"Per-account permission is not wired end-to-end: {permission}")
if 'id="permissionsDialog"' not in (ROOT / "users.html").read_text(encoding="utf-8"):
    fail("Per-account permission editor is missing")

settings = (ROOT / "settings.js").read_text(encoding="utf-8")
if not re.search(r'\btheme\s*:\s*"dark"', settings):
    fail("Default theme is not set to dark")

rules = (ROOT / "firestore.rules").read_text(encoding="utf-8")
required_security_markers = [
    "function isSuperAdmin()",
    "match /admins/{uid}",
    "match /records/{recordId}",
    "match /audit/{auditId}",
    "allow read, write:",
]
for marker in required_security_markers:
    if marker not in rules:
        fail(f"Existing Firestore security marker missing: {marker}")

print("Modern Dark foundation checks passed.")
print(f"Verified {len(PAGES)} application pages, theme defaults, accessibility rules and core Firestore security markers.")
