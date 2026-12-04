import { auth, db } from "./firebase.js";
import { onAuthStateChanged } from "https://www.gstatic.com/firebasejs/12.17.1/firebase-auth.js";
import { doc, getDoc } from "https://www.gstatic.com/firebasejs/12.17.1/firebase-firestore.js";

const required = document.body?.dataset?.requiredPermission;
if (required) {
  const overlay = document.createElement("div");
  overlay.id = "routePermissionGuard";
  overlay.dir = "rtl";
  Object.assign(overlay.style, {
    position: "fixed", inset: "0", zIndex: "2147483646", display: "grid",
    placeItems: "center", padding: "22px", background: "#07131df2",
    color: "#eff8f5", fontFamily: "Tahoma,Arial,sans-serif", textAlign: "center"
  });
  overlay.innerHTML = '<div style="max-width:480px;padding:28px;border:1px solid #31594a;border-radius:18px;background:#10231d"><div style="font-size:32px">🔐</div><h2>د لاسرسي صلاحیت کتل کېږي</h2><p>مهرباني وکړئ لږ شېبه انتظار وکړئ.</p></div>';
  document.documentElement.appendChild(overlay);

  const adminDefaults = new Set([
    "recordsCreate", "recordsUpdate", "reportsView", "reportsExport", "tasksManage",
    "tasksAssign", "documentsRead", "documentsUpload", "reviewsView", "reviewsSubmit"
  ]);
  const superOnly = new Set([
    "recordsDelete", "settingsManage", "formFieldsManage", "documentsDelete",
    "auditRead", "commentsModerate", "dailyContentManage", "usersManage"
  ]);
  const memberDefaults = new Set([
    "recordsRead", "settingsView", "presenceView", "presenceWrite", "tasksView",
    "tasksProgress", "notificationsRead", "notificationsMarkRead", "commentsView",
    "commentsCreate", "commentsInteract", "dailyContentView", "auditWrite"
  ]);
  function defaultGrant(role, key) {
    if (role === "superadmin") return true;
    if (superOnly.has(key)) return false;
    if (adminDefaults.has(key)) return role === "admin";
    return memberDefaults.has(key);
  }
  function deny(message) {
    overlay.innerHTML = '<div style="max-width:480px;padding:28px;border:1px solid #7b4545;border-radius:18px;background:#251716"><div style="font-size:32px">⛔</div><h2>د لاسرسي اجازه نشته</h2><p></p><a href="./dashboard.html" style="display:inline-block;margin-top:12px;padding:11px 18px;border-radius:10px;background:#236d4f;color:white;text-decoration:none">ډشبورډ ته ستنېدل</a></div>';
    overlay.querySelector("p").textContent = message;
  }
  onAuthStateChanged(auth, async (user) => {
    if (!user) { window.location.replace("./index.html"); return; }
    try {
      const snapshot = await getDoc(doc(db, "admins", user.uid));
      if (!snapshot.exists()) return deny("د دې حساب اداري پروفایل ونه موندل شو.");
      const profile = snapshot.data();
      const role = String(profile.role || "").toLowerCase();
      if (profile.active !== true || !["superadmin", "admin", "user"].includes(role)) {
        return deny("دا حساب فعال اداري صلاحیت نه لري.");
      }
      const permissions = profile.permissions && typeof profile.permissions === "object" ? profile.permissions : {};
      const allowed = role === "superadmin" ||
        (Object.prototype.hasOwnProperty.call(permissions, required)
          ? permissions[required] === true
          : defaultGrant(role, required));
      if (!allowed) return deny("ستاسې حساب ته د دې برخې اجازه نه ده ورکړل شوې.");
      overlay.remove();
    } catch (error) {
      console.error("Route permission check failed:", error);
      deny("د صلاحیت تصدیق ناکام شو؛ انټرنېټ او د Firestore قواعد وګورئ.");
    }
  });
}
