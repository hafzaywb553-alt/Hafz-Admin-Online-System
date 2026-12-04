import { db } from "./firebase.js";
import { listenAuth, logoutUser } from "./auth.js";
import {
  collection, doc, getDoc, getDocs, query, where, limit,
  runTransaction, serverTimestamp
} from "https://www.gstatic.com/firebasejs/12.17.1/firebase-firestore.js";

const $ = (id) => document.getElementById(id);
let session = null;
let entries = [];

function safe(value) { return String(value ?? "").trim(); }
function isSuperAdmin() { return safe(session?.profile?.role).toLowerCase() === "superadmin"; }
function formatDate(value) {
  try {
    const date = value?.toDate ? value.toDate() : new Date(value);
    return Number.isFinite(date.getTime())
      ? new Intl.DateTimeFormat(document.documentElement.lang || "ps-AF", { dateStyle: "medium", timeStyle: "short" }).format(date)
      : "—";
  } catch { return "—"; }
}
function showMessage(message, kind = "success") {
  const box = $("reviewMessage");
  box.textContent = safe(message);
  box.className = "rv-alert show " + (kind === "error" ? "error" : "success");
}
function field(label, value) {
  const item = document.createElement("div");
  item.className = "rv-item";
  const title = document.createElement("div");
  title.className = "rv-label";
  title.textContent = label;
  const text = document.createElement("div");
  text.className = "rv-value";
  text.textContent = safe(value) || "—";
  item.append(title, text);
  return item;
}
function render() {
  const root = $("reviewList");
  root.replaceChildren();
  $("pendingCount").textContent = new Intl.NumberFormat("ps-AF").format(entries.length);
  if (!entries.length) {
    const empty = document.createElement("article");
    empty.className = "rv-card rv-muted";
    empty.textContent = "اوس مهال د تایید په تمه ثبت نشته.";
    root.append(empty);
    return;
  }
  for (const entry of entries) {
    const card = document.createElement("article");
    card.className = "rv-card";
    const head = document.createElement("div");
    head.className = "rv-head";
    const title = document.createElement("strong");
    title.textContent = "د فورمي نمبر: " + (safe(entry.record?.formNumber) || "—");
    const tag = document.createElement("span");
    tag.className = "rv-tag";
    tag.textContent = "د تایید په تمه";
    head.append(title, tag);
    const meta = document.createElement("div");
    meta.className = "rv-muted";
    meta.textContent = "ثبت کوونکی: " + (safe(entry.submittedByName) || safe(entry.submittedBy)) + " · " + formatDate(entry.submittedAt);
    const grid = document.createElement("div");
    grid.className = "rv-grid";
    grid.append(
      field("نوم", [entry.record?.firstName, entry.record?.lastName].filter(Boolean).join(" ")),
      field("د پلار نوم", entry.record?.fatherName),
      field("د نیکه نوم", entry.record?.grandfatherName),
      field("تذکره", entry.record?.electronicTazkiraNumber || entry.record?.tazkira || entry.record?.paperTazkiraNumber),
      field("کټګوري", entry.record?.category),
      field("ولایت", entry.record?.originalLocation?.province || entry.record?.originalProvince)
    );
    const actions = document.createElement("div");
    actions.className = "rv-actions";
    const reject = document.createElement("button");
    reject.type = "button";
    reject.className = "btn btn-secondary";
    reject.textContent = "ردول";
    reject.addEventListener("click", () => decide(entry, "rejected"));
    const approve = document.createElement("button");
    approve.type = "button";
    approve.className = "btn btn-primary";
    approve.textContent = "تاییدول";
    approve.addEventListener("click", () => decide(entry, "approved"));
    if (!entry.recordExists) {
      const warning = document.createElement("p");
      warning.className = "rv-muted";
      warning.textContent = "اصلي ریکارډ پیدا نه شو؛ دا غوښتنه یوازې د تاریخ لپاره پاتې ده او پرېکړه پرې نه شي کېدای.";
      card.append(head, meta, warning);
    } else {
      actions.append(reject, approve);
      card.append(head, meta, grid, actions);
    }
    root.append(card);
  }
}
async function loadQueue() {
  if (!isSuperAdmin()) return;
  $("reviewList").textContent = "معلومات تازه کېږي...";
  try {
    const snapshot = await getDocs(query(
      collection(db, "record_reviews"),
      where("status", "==", "pending"),
      limit(100)
    ));
    entries = await Promise.all(snapshot.docs.map(async (item) => {
      const review = { id: item.id, ...item.data() };
      const recordSnapshot = await getDoc(doc(db, "records", safe(review.recordId)));
      return {
        ...review,
        recordExists: recordSnapshot.exists(),
        record: recordSnapshot.exists() ? recordSnapshot.data() : null
      };
    }));
    entries.sort((a, b) => {
      const ta = a.submittedAt?.toDate ? a.submittedAt.toDate().getTime() : 0;
      const tb = b.submittedAt?.toDate ? b.submittedAt.toDate().getTime() : 0;
      return tb - ta;
    });
    render();
  } catch (error) {
    console.error("Review queue error:", error);
    showMessage("د تایید لېست لوستل ناکام شول. د Firestore Rules او اتصال حالت وګورئ.", "error");
  }
}
async function decide(entry, decision) {
  if (!isSuperAdmin()) return;
  let note = "";
  if (decision === "rejected") {
    note = safe(window.prompt("د ردولو دلیل ولیکئ:"));
    if (!note) {
      showMessage("د ردولو لپاره د دلیل لیکل اړین دي.", "error");
      return;
    }
  } else if (!window.confirm("ایا دا ثبت تاییدوئ؟")) {
    return;
  }
  const reviewRef = doc(db, "record_reviews", entry.id);
  const recordRef = doc(db, "records", safe(entry.recordId));
  const eventRef = doc(collection(db, "record_review_events"));
  try {
    await runTransaction(db, async (tx) => {
      const [reviewSnapshot, recordSnapshot] = await Promise.all([
        tx.get(reviewRef),
        tx.get(recordRef)
      ]);
      if (!reviewSnapshot.exists() || !recordSnapshot.exists()) throw new Error("MISSING_RECORD");
      const currentReview = reviewSnapshot.data();
      const currentRecord = recordSnapshot.data();
      if (currentReview.status !== "pending") throw new Error("ALREADY_DECIDED");
      const isCurrentRequest = currentRecord.reviewRequestId === entry.id;
      tx.update(reviewRef, {
        status: decision,
        decisionNote: note,
        reviewedBy: session.user.uid,
        reviewedByName: safe(session.profile?.name) || safe(session.user.email),
        reviewedAt: serverTimestamp()
      });
      if (isCurrentRequest) {
        tx.update(recordRef, {
          reviewStatus: decision,
          reviewedBy: session.user.uid,
          reviewedByName: safe(session.profile?.name) || safe(session.user.email),
          reviewedAt: serverTimestamp(),
          reviewNote: note
        });
      }
      tx.set(eventRef, {
        reviewId: entry.id,
        recordId: safe(entry.recordId),
        action: decision,
        actorUid: session.user.uid,
        actorName: safe(session.profile?.name) || safe(session.user.email),
        note,
        createdAt: serverTimestamp()
      });
    });
    showMessage(decision === "approved" ? "ثبت په بریالیتوب تایید شو." : "ثبت رد شو او دلیل یې ثبت شو.");
    await loadQueue();
  } catch (error) {
    console.error("Review decision error:", error);
    const message = error?.message === "MISSING_RECORD"
      ? "اصلي ریکارډ پیدا نه شو."
      : error?.message === "ALREADY_DECIDED"
        ? "دا غوښتنه مخکې پرېکړه شوې؛ لېست تازه کړئ."
        : "پرېکړه خوندي نه شوه. د تایید صلاحیت او اتصال وګورئ.";
    showMessage(message, "error");
  }
}

$("refreshBtn").addEventListener("click", loadQueue);
$("backBtn").addEventListener("click", () => { window.location.href = "./dashboard.html"; });
$("logoutBtn").addEventListener("click", async () => {
  const result = await logoutUser();
  if (result?.success !== false) window.location.replace("./login.html");
  else showMessage(result?.message || "وتل ناکام شول.", "error");
});

listenAuth(async (nextSession) => {
  if (!nextSession) {
    window.location.replace("./login.html");
    return;
  }
  session = nextSession;
  if (!isSuperAdmin()) {
    $("reviewerBadge").textContent = "اجازه نشته";
    showMessage("دا برخه یوازې د Super Admin لپاره ده.", "error");
    $("reviewList").textContent = "ستاسو حساب د ثبتونو د تایید صلاحیت نه لري.";
    return;
  }
  $("reviewerBadge").textContent = "ستر اډمین: " + (safe(session.profile?.name) || safe(session.user.email));
  await loadQueue();
});
