import { db, storage } from "./firebase.js";
import { listenAuth, logoutUser } from "./auth.js";
import {
  collection, doc, getDocs, query, orderBy, limit,
  setDoc, deleteDoc, serverTimestamp
} from "https://www.gstatic.com/firebasejs/12.17.1/firebase-firestore.js";
import {
  ref, uploadBytes, getBytes, deleteObject
} from "https://www.gstatic.com/firebasejs/12.17.1/firebase-storage.js";

const $ = (id) => document.getElementById(id);
const MAX_BYTES = 20 * 1024 * 1024;
const ALLOWED_TYPES = new Set([
  "application/pdf",
  "application/msword",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  "application/vnd.ms-excel",
  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
  "image/png",
  "image/jpeg",
  "image/webp"
]);
let session = null;
let documents = [];

function safe(value) { return String(value ?? "").trim(); }
function isAdmin() {
  return ["admin", "superadmin"].includes(safe(session?.profile?.role).toLowerCase());
}
function isSuperAdmin() { return safe(session?.profile?.role).toLowerCase() === "superadmin"; }
function hasPermission(key, fallback = false) {
  if (isSuperAdmin()) return true;
  const permissions = session?.profile?.permissions;
  if (permissions && Object.prototype.hasOwnProperty.call(permissions, key)) return permissions[key] === true;
  return fallback;
}
function canReadDocuments() { return isAdmin() && hasPermission("documentsRead", true); }
function canUploadDocuments() { return isAdmin() && hasPermission("documentsUpload", true); }
function canDeleteDocuments() { return isAdmin() && hasPermission("documentsDelete", false); }
function showMessage(message, kind = "success") {
  const box = $("dcMessage");
  box.textContent = safe(message);
  box.className = "dc-alert show " + (kind === "error" ? "error" : "success");
}
function dateLabel(value) {
  try {
    const date = value?.toDate ? value.toDate() : new Date(value);
    return Number.isFinite(date.getTime())
      ? new Intl.DateTimeFormat(document.documentElement.lang || "ps-AF", {dateStyle:"medium",timeStyle:"short"}).format(date)
      : "—";
  } catch { return "—"; }
}
function render() {
  const root = $("documentList");
  root.replaceChildren();
  $("documentCount").textContent = new Intl.NumberFormat("ps-AF").format(documents.length);
  if (!documents.length) {
    const empty = document.createElement("p");
    empty.className = "dc-meta";
    empty.textContent = "تر اوسه کوم سند نه دی پورته شوی.";
    root.append(empty);
    return;
  }
  for (const item of documents) {
    const card = document.createElement("article");
    card.className = "dc-item";
    const details = document.createElement("div");
    const name = document.createElement("strong");
    name.textContent = safe(item.name) || "بې نومه سند";
    const meta = document.createElement("div");
    meta.className = "dc-meta";
    meta.textContent = [
      safe(item.category) || "عمومي",
      (Number(item.size || 0) / 1024 / 1024).toFixed(2) + " MB",
      dateLabel(item.createdAt),
      item.recordId ? "ریکارډ: " + safe(item.recordId) : ""
    ].filter(Boolean).join(" · ");
    details.append(name, meta);
    const actions = document.createElement("div");
    actions.className = "dc-actions";
    const open = document.createElement("button");
    open.type = "button";
    open.className = "btn btn-secondary";
    open.textContent = "سند وګوره";
    open.addEventListener("click", () => openDocument(item, false));
    const download = document.createElement("button");
    download.type = "button";
    download.className = "btn btn-secondary";
    download.textContent = "ښکته کول";
    download.addEventListener("click", () => openDocument(item, true));
    actions.append(open, download);
    if (canDeleteDocuments()) {
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "btn btn-secondary";
      remove.textContent = "حذف";
      remove.addEventListener("click", () => removeDocument(item));
      actions.append(remove);
    }
    card.append(details, actions);
    root.append(card);
  }
}
async function openDocument(item, download = false) {
  try {
    // getBytes is authorized by Storage Rules on every request.
    // Do not mint a long-lived Firebase download token URL for private records.
    const bytes = await getBytes(ref(storage, item.storagePath), MAX_BYTES);
    const objectUrl = URL.createObjectURL(new Blob([bytes], {
      type: item.contentType || "application/octet-stream"
    }));
    if (download && window.AndroidDownloadBridge?.saveFile) {
      const dataUrl = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result || ""));
        reader.onerror = () => reject(reader.error || new Error("File read failed"));
        reader.readAsDataURL(new Blob([bytes], {type: item.contentType || "application/octet-stream"}));
      });
      const base64 = dataUrl.split(",")[1] || "";
      if (!base64 || base64.length > 30000000) throw new Error("File exceeds Android save limit");
      window.AndroidDownloadBridge.saveFile(
        base64,
        safe(item.name) || "document",
        item.contentType || "application/octet-stream"
      );
    } else if (download) {
      const anchor = document.createElement("a");
      anchor.href = objectUrl;
      anchor.download = safe(item.name) || "document";
      document.body.append(anchor);
      anchor.click();
      anchor.remove();
    } else {
      const opened = window.open(objectUrl, "_blank", "noopener,noreferrer");
      if (!opened) {
        const anchor = document.createElement("a");
        anchor.href = objectUrl;
        anchor.target = "_blank";
        anchor.rel = "noopener noreferrer";
        anchor.textContent = "د سند د پرانیستلو لینک";
        showMessage("پاپ‌اپ بند دی؛ د سند د پرانیستلو لینک وکاروئ.", "error");
        $("dcMessage").append(" ", anchor);
      }
    }
    window.setTimeout(() => URL.revokeObjectURL(objectUrl), 60000);
  } catch (error) {
    console.error("Document read error:", error);
    showMessage("سند نه خلاصیږي؛ د Storage Rules، صلاحیت او فایل شتون وګورئ.", "error");
  }
}

async function loadDocuments() {
  if (!canReadDocuments()) return;
  try {
    const snapshot = await getDocs(query(
      collection(db, "documents"),
      orderBy("createdAt", "desc"),
      limit(100)
    ));
    documents = snapshot.docs.map((item) => ({id:item.id, ...item.data()}));
    render();
  } catch (error) {
    console.error("Document list error:", error);
    showMessage("د اسنادو لېست لوستل ناکام شول. د Firestore/Storage قواعد وګورئ.", "error");
  }
}
async function uploadDocument(event) {
  event.preventDefault();
  if (!canUploadDocuments()) return showMessage("ستاسې حساب د اسنادو د پورته کولو اجازه نه لري.", "error");
  const file = $("documentFile").files?.[0];
  if (!file) return showMessage("لومړی د سند فایل وټاکئ.", "error");
  if (!ALLOWED_TYPES.has(file.type)) return showMessage("دا فایل ډول نه منل کېږي؛ PDF، Word، Excel یا انځور وټاکئ.", "error");
  if (file.size <= 0 || file.size > MAX_BYTES) return showMessage("د فایل اندازه باید له ۲۰ MB څخه زیاته نه وي.", "error");

  const button = $("uploadBtn");
  button.disabled = true;
  button.textContent = "پورته کېږي...";
  const metadataRef = doc(collection(db, "documents"));
  const storagePath = "documents/" + session.user.uid + "/" + metadataRef.id;
  const objectRef = ref(storage, storagePath);
  try {
    await uploadBytes(objectRef, file, {contentType:file.type});
    try {
      await setDoc(metadataRef, {
        name: safe(file.name).slice(0, 180),
        contentType: file.type,
        size: file.size,
        category: safe($("documentCategory").value) || "general",
        description: safe($("documentDescription").value).slice(0, 500),
        recordId: safe($("documentRecordId").value).slice(0, 128),
        storagePath,
        uploadedBy: session.user.uid,
        uploadedByName: safe(session.profile?.name) || safe(session.user.email),
        createdAt: serverTimestamp()
      });
    } catch (metadataError) {
      await deleteObject(objectRef).catch(() => {});
      throw metadataError;
    }
    $("documentForm").reset();
    showMessage("سند په خوندي ډول پورته او ثبت شو.");
    await loadDocuments();
  } catch (error) {
    console.error("Document upload error:", error);
    showMessage("سند پورته نه شو. د Firebase Storage Rules، صلاحیت او اتصال تایید کړئ.", "error");
  } finally {
    button.disabled = false;
    button.textContent = "سند پورته کړه";
  }
}
async function removeDocument(item) {
  if (!canDeleteDocuments() || !window.confirm("ایا دا سند د تل لپاره حذفوئ؟")) return;
  try {
    await deleteObject(ref(storage, item.storagePath));
    await deleteDoc(doc(db, "documents", item.id));
    documents = documents.filter((entry) => entry.id !== item.id);
    render();
    showMessage("سند حذف شو.");
  } catch (error) {
    console.error("Document delete error:", error);
    showMessage("سند حذف نه شو؛ ممکن فایل له مخکې حذف شوی وي یا د صلاحیت ستونزه وي.", "error");
  }
}
$("documentForm").addEventListener("submit", uploadDocument);
$("refreshBtn").addEventListener("click", loadDocuments);
$("backBtn").addEventListener("click", () => { window.location.href = "./dashboard.html"; });
$("logoutBtn").addEventListener("click", async () => {
  const result = await logoutUser();
  if (result?.success !== false) window.location.replace("./login.html");
  else showMessage(result?.message || "وتل ناکام شول.", "error");
});
listenAuth(async (nextSession) => {
  if (!nextSession) { window.location.replace("./login.html"); return; }
  session = nextSession;
  if (!canReadDocuments()) {
    showMessage("ستاسې حساب د اسنادو د لیدلو اجازه نه لري.", "error");
    $("documentList").textContent = "اجازه نشته.";
    return;
  }
  $("uploadPanel").hidden = !canUploadDocuments();
  await loadDocuments();
});
