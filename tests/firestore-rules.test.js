import test, { before, after } from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import {
  initializeTestEnvironment,
  assertFails,
  assertSucceeds
} from "@firebase/rules-unit-testing";
import {
  collection,
  doc,
  getDoc,
  getDocs,
  query,
  where,
  setDoc,
  updateDoc,
  deleteDoc,
  Timestamp
} from "firebase/firestore";

const projectId = "demo-hafz-admin-online-system";
let testEnv;

before(async () => {
  const rules = await readFile(
    new URL("../firestore.rules", import.meta.url),
    "utf8"
  );

  testEnv = await initializeTestEnvironment({
    projectId,
    firestore: { rules }
  });

  await testEnv.withSecurityRulesDisabled(async (context) => {
    const db = context.firestore();
    await Promise.all([
      setDoc(doc(db, "admins", "super-1"), {
        uid: "super-1", email: "super@example.test", role: "superadmin", active: true
      }),
      setDoc(doc(db, "admins", "admin-1"), {
        uid: "admin-1", email: "admin@example.test", role: "admin", active: true
      }),
      setDoc(doc(db, "admins", "user-a"), {
        uid: "user-a", email: "user-a@example.test", role: "user", active: true
      }),
      setDoc(doc(db, "admins", "user-b"), {
        uid: "user-b", email: "user-b@example.test", role: "user", active: true
      }),
      setDoc(doc(db, "admins", "admin-limited"), {
        uid: "admin-limited",
        email: "limited@example.test",
        role: "admin",
        active: true,
        permissions: {
          recordsRead: false,
          recordsCreate: false,
          recordsUpdate: false,
          tasksAssign: false,
          documentsRead: false,
          documentsUpload: false,
          reviewsView: false,
          reviewsSubmit: false
        }
      }),
      setDoc(doc(db, "admins", "admin-granted"), {
        uid: "admin-granted",
        email: "granted@example.test",
        role: "admin",
        active: true,
        permissions: {
          recordsRead: true,
          recordsCreate: true,
          recordsUpdate: true,
          recordsDelete: true,
          reportsView: true,
          reportsExport: true,
          settingsView: true,
          settingsManage: true,
          formFieldsManage: true,
          presenceView: true,
          presenceWrite: true,
          tasksView: true,
          tasksManage: true,
          tasksProgress: true,
          tasksAssign: true,
          notificationsRead: true,
          notificationsMarkRead: true,
          documentsRead: true,
          documentsUpload: true,
          documentsDelete: true,
          reviewsView: true,
          reviewsSubmit: true,
          auditRead: true,
          auditWrite: true,
          commentsView: true,
          commentsCreate: true,
          commentsInteract: true,
          commentsModerate: true,
          dailyContentView: true,
          dailyContentManage: true
        }
      }),
      setDoc(doc(db, "records", "record-a"), {
        formNumber: "1001",
        firstName: "Test",
        reviewStatus: "pending",
        reviewRequestId: "review-a"
      }),
      setDoc(doc(db, "records", "record-delete-granted"), {
        formNumber: "delete-test",
        firstName: "Delete Test",
        createdBy: "admin-1",
        editable: true
      }),
      setDoc(doc(db, "audit", "audit-a"), {
        uid: "user-a",
        email: "user-a@example.test",
        action: "TEST",
        createdAt: Timestamp.now()
      }),
      setDoc(doc(db, "settings", "permission-test"), {
        name: "permission-test",
        enabled: true
      }),
      setDoc(doc(db, "record_reviews", "review-a"), {
        recordId: "record-a",
        submittedBy: "admin-1",
        submittedByName: "Admin",
        status: "pending",
        submittedAt: Timestamp.now()
      })
    ]);
  });
});

after(async () => {
  await testEnv?.cleanup();
});

test("Admin can create a task and recipient notification", async () => {
  const db = testEnv.authenticatedContext("admin-1", {
    email: "admin@example.test"
  }).firestore();

  const now = Timestamp.now();

  await assertSucceeds(setDoc(doc(db, "workflow_tasks", "task-a"), {
    title: "Review submitted form",
    description: "Check required fields.",
    recordId: "record-001",
    assignedTo: "user-a",
    createdBy: "admin-1",
    createdByName: "Admin",
    status: "pending",
    createdAt: now,
    updatedAt: now
  }));

  await assertSucceeds(setDoc(doc(db, "notifications", "notice-a"), {
    targetUid: "user-a",
    title: "A task was assigned",
    body: "Review submitted form",
    type: "task_assigned",
    relatedTaskId: "task-a",
    createdBy: "admin-1",
    createdAt: now,
    read: false
  }));
});

test("Assigned member can list own tasks and update only progress fields", async () => {
  const db = testEnv.authenticatedContext("user-a", {
    email: "user-a@example.test"
  }).firestore();

  const ownTasks = await assertSucceeds(getDocs(query(
    collection(db, "workflow_tasks"),
    where("assignedTo", "==", "user-a")
  )));
  assert.equal(ownTasks.size, 1);

  await assertSucceeds(updateDoc(doc(db, "workflow_tasks", "task-a"), {
    status: "completed",
    completionNote: "",
    completedAt: Timestamp.now(),
    updatedAt: Timestamp.now()
  }));

  await assertFails(updateDoc(doc(db, "workflow_tasks", "task-a"), {
    title: "Changed title by member"
  }));
});

test("A different member cannot read another member's task", async () => {
  const db = testEnv.authenticatedContext("user-b", {
    email: "user-b@example.test"
  }).firestore();

  await assertFails(getDoc(doc(db, "workflow_tasks", "task-a")));
});

test("Member can read and mark only their own notification as read", async () => {
  const db = testEnv.authenticatedContext("user-a", {
    email: "user-a@example.test"
  }).firestore();

  await assertSucceeds(getDoc(doc(db, "notifications", "notice-a")));
  await assertSucceeds(updateDoc(doc(db, "notifications", "notice-a"), {
    read: true,
    readAt: Timestamp.now()
  }));
  await assertFails(updateDoc(doc(db, "notifications", "notice-a"), {
    body: "Tampered notification"
  }));
});

test("Different member cannot read another member's notification", async () => {
  const db = testEnv.authenticatedContext("user-b", {
    email: "user-b@example.test"
  }).firestore();

  await assertFails(getDoc(doc(db, "notifications", "notice-a")));
});

test("Normal member cannot create workflow tasks or notifications", async () => {
  const db = testEnv.authenticatedContext("user-a", {
    email: "user-a@example.test"
  }).firestore();

  const now = Timestamp.now();

  await assertFails(setDoc(doc(db, "workflow_tasks", "task-forbidden"), {
    title: "Unauthorized task",
    description: "",
    recordId: "",
    assignedTo: "user-b",
    createdBy: "user-a",
    createdByName: "Member",
    status: "pending",
    createdAt: now,
    updatedAt: now
  }));

  await assertFails(setDoc(doc(db, "notifications", "notice-forbidden"), {
    targetUid: "user-b",
    title: "Unauthorized notice",
    body: "",
    type: "task_assigned",
    relatedTaskId: "task-a",
    createdBy: "user-a",
    createdAt: now,
    read: false
  }));
});


test("Admin can submit a pending review but cannot approve it", async () => {
  const db = testEnv.authenticatedContext("admin-1", {
    email: "admin@example.test"
  }).firestore();
  const now = Timestamp.now();

  await assertSucceeds(setDoc(doc(db, "record_reviews", "review-admin-new"), {
    recordId: "record-a",
    submittedBy: "admin-1",
    submittedByName: "Admin",
    status: "pending",
    submittedAt: now
  }));

  await assertSucceeds(setDoc(doc(db, "record_review_events", "event-admin-new"), {
    reviewId: "review-admin-new",
    recordId: "record-a",
    action: "submitted",
    actorUid: "admin-1",
    actorName: "Admin",
    note: "",
    createdAt: now
  }));

  await assertFails(updateDoc(doc(db, "record_reviews", "review-a"), {
    status: "approved",
    decisionNote: "",
    reviewedBy: "admin-1",
    reviewedByName: "Admin",
    reviewedAt: now
  }));
});

test("Only Super Admin can decide a review and append immutable history", async () => {
  const db = testEnv.authenticatedContext("super-1", {
    email: "super@example.test"
  }).firestore();
  const now = Timestamp.now();

  await assertSucceeds(updateDoc(doc(db, "record_reviews", "review-a"), {
    status: "approved",
    decisionNote: "Verified.",
    reviewedBy: "super-1",
    reviewedByName: "Super Admin",
    reviewedAt: now
  }));

  await assertSucceeds(updateDoc(doc(db, "records", "record-a"), {
    reviewStatus: "approved",
    reviewedBy: "super-1",
    reviewedByName: "Super Admin",
    reviewedAt: now,
    reviewNote: "Verified."
  }));

  await assertSucceeds(setDoc(doc(db, "record_review_events", "event-approved"), {
    reviewId: "review-a",
    recordId: "record-a",
    action: "approved",
    actorUid: "super-1",
    actorName: "Super Admin",
    note: "Verified.",
    createdAt: now
  }));

  await assertFails(updateDoc(doc(db, "record_review_events", "event-approved"), {
    note: "Altered history"
  }));
});

test("A regular member cannot read or create review requests", async () => {
  const db = testEnv.authenticatedContext("user-a", {
    email: "user-a@example.test"
  }).firestore();

  await assertFails(getDoc(doc(db, "record_reviews", "review-a")));
  await assertFails(setDoc(doc(db, "record_reviews", "review-user"), {
    recordId: "record-a",
    submittedBy: "user-a",
    submittedByName: "Member",
    status: "pending",
    submittedAt: Timestamp.now()
  }));
});


test("Super Admin per-account grants restrict record access and writes", async () => {
  const db = testEnv.authenticatedContext("admin-limited", {
    email: "limited@example.test"
  }).firestore();

  await assertFails(getDoc(doc(db, "records", "record-a")));
  await assertFails(setDoc(doc(db, "records", "record-limited"), {
    createdBy: "admin-limited",
    formNumber: "2002",
    editable: true
  }));
  await assertFails(setDoc(doc(db, "workflow_tasks", "task-limited"), {
    title: "Restricted assignment",
    description: "",
    recordId: "",
    assignedTo: "user-a",
    createdBy: "admin-limited",
    createdByName: "Limited",
    status: "pending",
    createdAt: Timestamp.now(),
    updatedAt: Timestamp.now()
  }));
  await assertFails(getDocs(query(
    collection(db, "record_reviews"),
    where("status", "==", "pending")
  )));
});


test("Expanded per-account grants control settings, audit access and record deletion", async () => {
  const limited = testEnv.authenticatedContext("admin-limited", {
    email: "limited@example.test"
  }).firestore();
  const granted = testEnv.authenticatedContext("admin-granted", {
    email: "granted@example.test"
  }).firestore();

  await assertFails(setDoc(doc(limited, "settings", "limited-setting"), {
    enabled: true
  }));
  await assertFails(setDoc(doc(limited, "formic_settings", "limited-field-config"), {
    fields: []
  }));
  await assertFails(getDoc(doc(limited, "audit", "audit-a")));
  await assertFails(deleteDoc(doc(limited, "records", "record-delete-granted")));

  await assertSucceeds(setDoc(doc(granted, "settings", "granted-setting"), {
    enabled: true
  }));
  await assertSucceeds(setDoc(doc(granted, "formic_settings", "granted-field-config"), {
    fields: []
  }));
  await assertSucceeds(getDoc(doc(granted, "audit", "audit-a")));
  await assertSucceeds(deleteDoc(doc(granted, "records", "record-delete-granted")));
});
