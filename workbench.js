import { db, auth } from "./firebase.js";
import { listenAuth, logoutUser } from "./auth.js";
import {
  collection, doc, getDoc, getDocs, query, where, limit,
  writeBatch, updateDoc, serverTimestamp
} from "https://www.gstatic.com/firebasejs/12.17.1/firebase-firestore.js";
import { writeAudit } from "./audit.js";

const $ = (id) => document.getElementById(id);
let session = null;
let tasks = [];
let notices = [];

function safe(value) {
  return String(value ?? "").trim();
}

function dateLabel(value) {
  try {
    const date = value?.toDate ? value.toDate() : new Date(value);
    if (!Number.isFinite(date.getTime())) return "—";
    return new Intl.DateTimeFormat(
      document.documentElement.lang || "ps",
      { dateStyle: "medium", timeStyle: "short" }
    ).format(date);
  } catch {
    return "—";
  }
}

function showMessage(message, kind = "success") {
  const box = $("wbMessage");
  box.textContent = safe(message);
  box.className = "wb-alert show " + (kind === "error" ? "error" : "success");
}

function clearMessage() {
  $("wbMessage").textContent = "";
  $("wbMessage").className = "wb-alert";
}

function isAdmin() {
  const role = safe(session?.profile?.role).toLowerCase();
  return role === "admin" || role === "superadmin";
}

function hasPermission(key, fallback = false) {
  if (safe(session?.profile?.role).toLowerCase() === "superadmin") return true;
  const permissions = session?.profile?.permissions;
  if (permissions && Object.prototype.hasOwnProperty.call(permissions, key)) return permissions[key] === true;
  return fallback;
}

function canAssignTasks() { return isAdmin() && hasPermission("tasksAssign", true); }
function canManageTasks() { return isAdmin() && hasPermission("tasksManage", true); }
function canProgressOwnTasks() { return hasPermission("tasksProgress", true); }

function renderTasks() {
  const root = $("taskList");
  root.replaceChildren();
  $("taskCount").textContent = new Intl.NumberFormat("ps-AF").format(tasks.length);

  if (!tasks.length) {
    const empty = document.createElement("div");
    empty.className = "wb-empty";
    empty.textContent = "اوس مهال کومه دنده نشته.";
    root.append(empty);
    return;
  }

  tasks.sort((a, b) => {
    const da = a.createdAt?.toDate ? a.createdAt.toDate().getTime() : 0;
    const dbb = b.createdAt?.toDate ? b.createdAt.toDate().getTime() : 0;
    return dbb - da;
  });

  for (const task of tasks) {
    const card = document.createElement("article");
    card.className = "wb-task";

    const top = document.createElement("div");
    top.className = "wb-task-top";
    const title = document.createElement("strong");
    title.textContent = safe(task.title) || "بې سرلیکه دنده";
    const status = document.createElement("span");
    status.className = "wb-pill";
    status.textContent = task.status === "completed" ? "بشپړه شوې" :
      task.status === "in_progress" ? "تر کار لاندې" : "پاتې";
    top.append(title, status);

    const description = document.createElement("p");
    description.className = "wb-muted";
    description.textContent = safe(task.description) || "تشریح نه ده ورکړل شوې.";

    const meta = document.createElement("div");
    meta.className = "wb-meta";
    const creator = document.createElement("span");
    creator.textContent = "سپارونکی: " + (safe(task.createdByName) || safe(task.createdBy));
    const assigned = document.createElement("span");
    assigned.textContent = "مسئول UID: " + safe(task.assignedTo);
    const created = document.createElement("span");
    created.textContent = "نېټه: " + dateLabel(task.createdAt);
    meta.append(creator, assigned, created);

    card.append(top, description, meta);

    if (task.recordId) {
      const record = document.createElement("div");
      record.className = "wb-meta";
      record.textContent = "اړوند ریکارډ ID: " + safe(task.recordId);
      card.append(record);
    }

    const canUpdate = (canManageTasks() || (task.assignedTo === session.user.uid && canProgressOwnTasks()));
    if (canUpdate && task.status !== "completed") {
      const actions = document.createElement("div");
      actions.className = "wb-actions";
      const progress = document.createElement("button");
      progress.type = "button";
      progress.className = "btn btn-secondary";
      progress.textContent = "تر کار لاندې";
      progress.addEventListener("click", () => changeTaskStatus(task.id, "in_progress"));
      const complete = document.createElement("button");
      complete.type = "button";
      complete.className = "btn btn-primary";
      complete.textContent = "بشپړه شوه";
      complete.addEventListener("click", () => changeTaskStatus(task.id, "completed"));
      actions.append(progress, complete);
      card.append(actions);
    }
    root.append(card);
  }
}

function renderNotices() {
  const root = $("noticeList");
  root.replaceChildren();
  $("noticeCount").textContent = new Intl.NumberFormat("ps-AF").format(notices.length);

  if (!notices.length) {
    const empty = document.createElement("div");
    empty.className = "wb-empty";
    empty.textContent = "نوې خبرتیا نشته.";
    root.append(empty);
    return;
  }

  notices.sort((a, b) => {
    const da = a.createdAt?.toDate ? a.createdAt.toDate().getTime() : 0;
    const dbb = b.createdAt?.toDate ? b.createdAt.toDate().getTime() : 0;
    return dbb - da;
  });

  for (const notice of notices) {
    const item = document.createElement("article");
    item.className = "wb-notice";
    const title = document.createElement("strong");
    title.textContent = safe(notice.title) || "خبرتیا";
    const body = document.createElement("p");
    body.className = "wb-muted";
    body.textContent = safe(notice.body);
    const when = document.createElement("small");
    when.className = "wb-muted";
    when.textContent = dateLabel(notice.createdAt);
    item.append(title, body, when);

    if (notice.read !== true) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "btn btn-secondary";
      button.textContent = "د لوستل شوو په توګه نښه کړه";
      button.addEventListener("click", () => markNoticeRead(notice.id));
      item.append(button);
    }
    root.append(item);
  }
}

async function loadData() {
  clearMessage();
  try {
    const taskQuery = isAdmin()
      ? query(collection(db, "workflow_tasks"), limit(100))
      : query(collection(db, "workflow_tasks"), where("assignedTo", "==", session.user.uid), limit(100));
    const noticeQuery = query(
      collection(db, "notifications"),
      where("targetUid", "==", session.user.uid),
      limit(50)
    );

    const [taskSnapshot, noticeSnapshot] = await Promise.all([
      getDocs(taskQuery),
      getDocs(noticeQuery)
    ]);

    tasks = taskSnapshot.docs.map((snap) => ({ id: snap.id, ...snap.data() }));
    notices = noticeSnapshot.docs.map((snap) => ({ id: snap.id, ...snap.data() }));
    renderTasks();
    renderNotices();
  } catch (error) {
    console.error("Workbench load error:", error);
    showMessage(
      "د معلوماتو لوستل ناکام شول. د Firestore Rules او انټرنېټ اتصال وګورئ.",
      "error"
    );
  }
}

async function createTask(event) {
  event.preventDefault();
  if (!canAssignTasks()) {
    showMessage("ستاسې حساب د دندو د سپارلو اجازه نه لري.", "error");
    return;
  }

  const title = safe($("taskTitle").value);
  const description = safe($("taskDescription").value);
  const assignedTo = safe($("assignedTo").value);
  const recordId = safe($("recordId").value);

  if (title.length < 3 || title.length > 140 || !assignedTo || assignedTo.length > 128) {
    showMessage("سرلیک او د مسئول UID سم او بشپړ ولیکئ.", "error");
    return;
  }
  if (description.length > 1500 || recordId.length > 128) {
    showMessage("د تشریح یا ریکارډ ID اوږدوالی له ټاکلي حد څخه زیات دی.", "error");
    return;
  }

  const button = $("createTaskBtn");
  button.disabled = true;
  try {
    const assignedProfile = await getDoc(doc(db, "admins", assignedTo));
    if (!assignedProfile.exists() || assignedProfile.data()?.active !== true) {
      throw new Error("ASSIGNEE_NOT_ACTIVE");
    }

    const batch = writeBatch(db);
    const taskRef = doc(collection(db, "workflow_tasks"));
    const noticeRef = doc(collection(db, "notifications"));
    const taskData = {
      title,
      description,
      recordId,
      assignedTo,
      createdBy: session.user.uid,
      createdByName: safe(session.profile?.name) || safe(session.user.email),
      status: "pending",
      createdAt: serverTimestamp(),
      updatedAt: serverTimestamp()
    };
    batch.set(taskRef, taskData);
    batch.set(noticeRef, {
      targetUid: assignedTo,
      title: "نوې دنده درسپارل شوې",
      body: title,
      type: "task_assigned",
      relatedTaskId: taskRef.id,
      createdBy: session.user.uid,
      createdAt: serverTimestamp(),
      read: false
    });
    await batch.commit();
    await writeAudit("TASK_CREATED", "دنده وسپارل شوه: " + title);
    $("taskForm").reset();
    showMessage("دنده او خبرتیا په بریالیتوب ثبت شول.");
    await loadData();
  } catch (error) {
    console.error("Create task error:", error);
    showMessage(
      error?.message === "ASSIGNEE_NOT_ACTIVE"
        ? "دا UID په Admin لېست کې فعال حساب نه لري؛ اصلي UID بیا وګورئ."
        : "دنده ثبت نه شوه. د مسئول حساب، صلاحیت او انټرنېټ اتصال وګورئ.",
      "error"
    );
  } finally {
    button.disabled = false;
  }
}

async function changeTaskStatus(taskId, status) {
  if (!["in_progress", "completed"].includes(status)) return;
  try {
    const task = tasks.find((item) => item.id === taskId);
    if (!task) return;
    await updateDoc(doc(db, "workflow_tasks", taskId), {
      status,
      completionNote: "",
      completedAt: status === "completed" ? serverTimestamp() : null,
      updatedAt: serverTimestamp()
    });
    await writeAudit("TASK_STATUS_CHANGED", "دندې حالت بدل شو: " + taskId + " → " + status);
    showMessage(status === "completed" ? "دنده بشپړه شوه." : "دنده تر کار لاندې شوه.");
    await loadData();
  } catch (error) {
    console.error("Task status error:", error);
    showMessage("د دندې حالت بدل نه شو؛ کېدای شي صلاحیت یا اتصال موجود نه وي.", "error");
  }
}

async function markNoticeRead(noticeId) {
  try {
    await updateDoc(doc(db, "notifications", noticeId), {
      read: true,
      readAt: serverTimestamp()
    });
    notices = notices.map((item) => item.id === noticeId ? { ...item, read: true } : item);
    renderNotices();
  } catch (error) {
    console.error("Notification update error:", error);
    showMessage("خبرتیا د لوستل شوو په توګه نښه نه شوه.", "error");
  }
}

$("taskForm").addEventListener("submit", createTask);
$("refreshBtn").addEventListener("click", loadData);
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
  $("currentUserBadge").textContent =
    (safe(session.profile?.name) || safe(session.user.email)) +
    " · " + (isAdmin() ? "مدیر" : "کاروونکی");
  $("createTaskPanel").hidden = !canAssignTasks();
  await loadData();
});
