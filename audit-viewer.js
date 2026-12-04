import { db } from "./firebase.js";
import { listenAuth, logoutUser } from "./auth.js";
import {
  collection, getDocs, query, orderBy, limit
} from "https://www.gstatic.com/firebasejs/12.17.1/firebase-firestore.js";

const $ = (id) => document.getElementById(id);
let session = null;
let entries = [];

function clean(value) {
  return String(value ?? "").trim();
}

function showMessage(message, kind = "error") {
  const el = $("auditMessage");
  el.textContent = clean(message);
  el.className = "audit-message show " + (kind === "error" ? "error" : "");
}

function hideMessage() {
  $("auditMessage").textContent = "";
  $("auditMessage").className = "audit-message";
}

function dateValue(value) {
  try {
    const date = value?.toDate ? value.toDate() : new Date(value);
    return Number.isFinite(date.getTime()) ? date : null;
  } catch {
    return null;
  }
}

function formatDate(value) {
  const date = dateValue(value);
  if (!date) return "وخت نه دی ثبت شوی";
  try {
    return new Intl.DateTimeFormat(
      document.documentElement.lang || "ps-AF",
      { dateStyle: "medium", timeStyle: "medium" }
    ).format(date);
  } catch {
    return date.toISOString();
  }
}

function render() {
  const search = clean($("auditSearch").value).toLocaleLowerCase();
  const action = $("auditActionFilter").value;
  const filtered = entries.filter((entry) => {
    if (action && clean(entry.action) !== action) return false;
    const haystack = [
      entry.action, entry.details, entry.uid, entry.email
    ].map(clean).join(" ").toLocaleLowerCase();
    return !search || haystack.includes(search);
  });

  $("auditCount").textContent = new Intl.NumberFormat("ps-AF").format(filtered.length);
  const root = $("auditList");
  root.replaceChildren();

  if (!filtered.length) {
    const empty = document.createElement("div");
    empty.className = "audit-empty";
    empty.textContent = entries.length
      ? "د ټاکل شوو لټون/فلټر لپاره کوم فعالیت ونه موندل شو."
      : "تر اوسه د لوستلو وړ فعالیت نه دی ثبت شوی.";
    root.append(empty);
    return;
  }

  const fragment = document.createDocumentFragment();
  for (const entry of filtered) {
    const card = document.createElement("article");
    card.className = "audit-item";

    const top = document.createElement("div");
    top.className = "audit-item-top";

    const title = document.createElement("strong");
    title.className = "audit-action";
    title.textContent = clean(entry.action) || "بې نومه عمل";

    const date = document.createElement("span");
    date.className = "audit-pill";
    date.textContent = formatDate(entry.time || entry.createdAt);

    const meta = document.createElement("div");
    meta.className = "audit-meta";
    const email = document.createElement("span");
    email.textContent = "حساب: " + (clean(entry.email) || "نه دی ثبت");
    const uid = document.createElement("span");
    uid.textContent = "UID: " + (clean(entry.uid) || "نه دی ثبت");
    meta.append(email, uid);

    const details = document.createElement("p");
    details.className = "audit-details";
    details.textContent = clean(entry.details) || "تشریح نه ده ثبت شوې.";

    top.append(title, date);
    card.append(top, meta, details);
    fragment.append(card);
  }
  root.append(fragment);
}

function rebuildActionFilter() {
  const select = $("auditActionFilter");
  const previous = select.value;
  const actions = [...new Set(entries.map(entry => clean(entry.action)).filter(Boolean))]
    .sort((a, b) => a.localeCompare(b));
  select.replaceChildren();
  const all = document.createElement("option");
  all.value = "";
  all.textContent = "ټول فعالیتونه";
  select.append(all);
  for (const action of actions) {
    const option = document.createElement("option");
    option.value = action;
    option.textContent = action;
    select.append(option);
  }
  if (actions.includes(previous)) select.value = previous;
}

async function loadAudit() {
  hideMessage();
  $("auditList").textContent = "د فعالیتونو معلومات تازه کېږي...";
  $("refreshAuditBtn").disabled = true;
  try {
    const snapshot = await getDocs(query(
      collection(db, "audit"),
      orderBy("time", "desc"),
      limit(100)
    ));
    entries = snapshot.docs.map(item => ({ id: item.id, ...item.data() }));
    rebuildActionFilter();
    render();
  } catch (error) {
    console.error("Audit history load failed:", error);
    entries = [];
    render();
    showMessage(
      "د فعالیتونو تاریخ ونه لوستل شو. د auditRead صلاحیت، د Firestore قواعد او انټرنېټ اتصال وګورئ."
    );
  } finally {
    $("refreshAuditBtn").disabled = false;
  }
}

$("auditSearch").addEventListener("input", render);
$("auditActionFilter").addEventListener("change", render);
$("refreshAuditBtn").addEventListener("click", loadAudit);
$("backAuditBtn").addEventListener("click", () => { window.location.href = "./dashboard.html"; });
$("logoutAuditBtn").addEventListener("click", async () => {
  const result = await logoutUser();
  if (result?.success !== false) window.location.replace("./login.html");
  else showMessage(result?.message || "له سیستم څخه وتل ناکام شول.");
});

listenAuth(async (nextSession) => {
  if (!nextSession) {
    window.location.replace("./index.html");
    return;
  }
  session = nextSession;
  const role = clean(session.profile?.role).toLowerCase();
  const allowed = role === "superadmin" ||
    (role === "admin" && session.profile?.permissions?.auditRead === true);
  $("auditAccount").textContent =
    (clean(session.profile?.name) || clean(session.user?.email) || "فعال حساب");
  if (!allowed) {
    showMessage("ستاسې حساب ته د امنیتي فعالیتونو د لیدلو اجازه نشته.");
    $("auditList").textContent = "اجازه نشته.";
    return;
  }
  await loadAudit();
});
