import test, { before, after } from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import {
  initializeTestEnvironment,
  assertFails,
  assertSucceeds
} from "@firebase/rules-unit-testing";
import { ref, uploadBytes, getBytes, deleteObject } from "firebase/storage";
import { doc, setDoc } from "firebase/firestore";

const projectId = "demo-hafz-admin-online-system";
let testEnv;

before(async () => {
  const [storageRules, firestoreRules] = await Promise.all([
    readFile(new URL("../storage.rules", import.meta.url), "utf8"),
    readFile(new URL("../firestore.rules", import.meta.url), "utf8")
  ]);
  testEnv = await initializeTestEnvironment({
    projectId,
    storage: { rules: storageRules },
    firestore: { rules: firestoreRules }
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
      setDoc(doc(db, "admins", "admin-limited"), {
        uid: "admin-limited", email: "limited@example.test", role: "admin", active: true,
        permissions: { documentsRead: false, documentsUpload: false }
      }),
      setDoc(doc(db, "admins", "admin-delete-granted"), {
        uid: "admin-delete-granted", email: "delete@example.test", role: "admin", active: true,
        permissions: { documentsRead: true, documentsUpload: true, documentsDelete: true }
      })
    ]);
  });
});

after(async () => {
  await testEnv?.cleanup();
});

test("Active Admin can upload an allowed document into own UID folder", async () => {
  const storage = testEnv.authenticatedContext("admin-1", {
    email: "admin@example.test"
  }).storage();
  const file = ref(storage, "documents/admin-1/sample.pdf");
  await assertSucceeds(uploadBytes(file, new Uint8Array([1, 2, 3]), {
    contentType: "application/pdf"
  }));
  await assertSucceeds(getBytes(file));
});

test("Admin cannot upload to another UID folder or upload disallowed files", async () => {
  const storage = testEnv.authenticatedContext("admin-1", {
    email: "admin@example.test"
  }).storage();
  await assertFails(uploadBytes(
    ref(storage, "documents/super-1/not-owned.pdf"),
    new Uint8Array([1, 2, 3]),
    { contentType: "application/pdf" }
  ));
  await assertFails(uploadBytes(
    ref(storage, "documents/admin-1/malware.exe"),
    new Uint8Array([1, 2, 3]),
    { contentType: "application/x-msdownload" }
  ));
});

test("Normal member cannot read or upload documents; Super Admin can delete", async () => {
  const memberStorage = testEnv.authenticatedContext("user-a", {
    email: "user-a@example.test"
  }).storage();
  await assertFails(getBytes(ref(memberStorage, "documents/admin-1/sample.pdf")));
  await assertFails(uploadBytes(
    ref(memberStorage, "documents/user-a/denied.pdf"),
    new Uint8Array([1, 2, 3]),
    { contentType: "application/pdf" }
  ));

  const superStorage = testEnv.authenticatedContext("super-1", {
    email: "super@example.test"
  }).storage();
  await assertSucceeds(deleteObject(ref(superStorage, "documents/admin-1/sample.pdf")));
});


test("Per-account document grants deny Storage reads and writes", async () => {
  const adminStorage = testEnv.authenticatedContext("admin-1", {
    email: "admin@example.test"
  }).storage();
  const visibleFile = ref(adminStorage, "documents/admin-1/visible.pdf");
  await assertSucceeds(uploadBytes(visibleFile, new Uint8Array([4, 5, 6]), {
    contentType: "application/pdf"
  }));

  const storage = testEnv.authenticatedContext("admin-limited", {
    email: "limited@example.test"
  }).storage();
  await assertFails(uploadBytes(
    ref(storage, "documents/admin-limited/blocked.pdf"),
    new Uint8Array([1, 2, 3]),
    { contentType: "application/pdf" }
  ));
  await assertFails(getBytes(ref(storage, "documents/admin-1/visible.pdf")));
});


test("Explicit documentsDelete grant permits Storage deletion", async () => {
  const ownerStorage = testEnv.authenticatedContext("admin-1", {
    email: "admin@example.test"
  }).storage();
  const file = ref(ownerStorage, "documents/admin-1/delete-grant.pdf");
  await assertSucceeds(uploadBytes(file, new Uint8Array([7, 8, 9]), {
    contentType: "application/pdf"
  }));

  const grantedStorage = testEnv.authenticatedContext("admin-delete-granted", {
    email: "delete@example.test"
  }).storage();
  await assertSucceeds(deleteObject(ref(grantedStorage, "documents/admin-1/delete-grant.pdf")));
});
