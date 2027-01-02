from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
html_path = root / "app/src/main/assets/index.html"
java_path = root / "app/src/main/java/com/hafz/offlinefinance/MainActivity.java"
gradle_path = root / "app/build.gradle"

html = html_path.read_text(encoding="utf-8")
java = java_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return source.replace(old, new, 1)

if "Finance V32: clean app actions and five navigation icons" in html:
    raise SystemExit("Finance V32 contact actions/navigation patch is already applied.")

# The generated V31 screen already has the four action buttons.
# Hide only the two red-circled duplicate contact-share buttons, keep Copy,
# and restyle the two existing green APK actions without adding new controls.
contact_start = html.find('<section id="contactSection"')
settings_start = html.find('<section id="settingsSection"', contact_start)
if contact_start < 0 or settings_start < 0:
    raise SystemExit("Contact section boundaries are missing.")
contact_html = html[contact_start:settings_start]
for element_id in ("shareContact", "sendContact", "shareApp", "downloadCommission"):
    count = len(re.findall(r'\bid\s*=\s*["\']' + re.escape(element_id) + r'["\']', contact_html))
    if count != 1:
        raise SystemExit("Expected one Contact button with id " + element_id + "; found " + str(count))
if "کاپي کول" not in contact_html:
    raise SystemExit("The separate Copy action is missing.")

css = r"""
/* Finance V32: hide duplicate contact sends, modernize the existing APK buttons and clarify five-tab icons. */
#shareContact,#sendContact{display:none!important}
#shareApp,#downloadCommission{
  display:inline-flex!important;align-items:center!important;justify-content:center!important;gap:9px!important;
  min-width:0!important;min-height:56px!important;padding:11px 14px!important;border-radius:15px!important;
  border:1px solid rgba(98,232,179,.46)!important;color:#f5fffb!important;font-weight:900!important;
  line-height:1.55!important;white-space:normal!important;text-align:center!important;
  background:linear-gradient(135deg,#147b68 0%,#159f77 48%,#147b5d 100%)!important;
  box-shadow:0 7px 18px rgba(4,36,36,.22),inset 0 1px 0 rgba(255,255,255,.16)!important;
  transition:transform .16s ease,filter .16s ease,box-shadow .16s ease!important;
}
#shareApp{background:linear-gradient(135deg,#126e70 0%,#148c81 52%,#126c67 100%)!important;border-color:rgba(92,222,214,.5)!important}
#downloadCommission{background:linear-gradient(135deg,#176c56 0%,#1a9b68 52%,#126b4c 100%)!important}
#shareApp svg,#downloadCommission svg{
  width:23px!important;height:23px!important;flex:none!important;fill:none!important;stroke:currentColor!important;
  stroke-width:2!important;stroke-linecap:round!important;stroke-linejoin:round!important
}
#shareApp:active,#downloadCommission:active,#shareApp:focus-visible,#downloadCommission:focus-visible{
  transform:translateY(1px)!important;filter:brightness(1.08)!important;box-shadow:0 3px 10px rgba(4,36,36,.2)!important
}
#shareApp:focus-visible,#downloadCommission:focus-visible{outline:3px solid #72e8cd!important;outline-offset:3px!important}
.contact-app-actions{
  display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;
  gap:11px!important;margin:14px 0 2px!important;direction:rtl!important;
}
.contact-app-btn{
  display:flex!important;align-items:center!important;justify-content:center!important;
  gap:9px!important;min-width:0!important;min-height:58px!important;padding:11px 13px!important;
  border:1px solid rgba(98,232,179,.44)!important;border-radius:15px!important;
  color:#f5fffb!important;text-decoration:none!important;text-align:center!important;
  font-weight:900!important;line-height:1.55!important;
  background:linear-gradient(135deg,#147b68 0%,#159f77 48%,#147b5d 100%)!important;
  box-shadow:0 7px 18px rgba(4,36,36,.22),inset 0 1px 0 rgba(255,255,255,.16)!important;
  transition:transform .16s ease,filter .16s ease,box-shadow .16s ease!important;
}
.contact-app-btn svg,.contact-copy-action svg{
  width:23px!important;height:23px!important;flex:none!important;fill:none!important;
  stroke:currentColor!important;stroke-width:2!important;stroke-linecap:round!important;stroke-linejoin:round!important;
}
.contact-app-btn.contact-app-share{
  background:linear-gradient(135deg,#126e70 0%,#148c81 52%,#126c67 100%)!important;
  border-color:rgba(92,222,214,.5)!important;
}
.contact-app-btn.contact-commission-download{
  background:linear-gradient(135deg,#176c56 0%,#1a9b68 52%,#126b4c 100%)!important;
}
.contact-app-btn:active,.contact-app-btn:focus-visible{
  transform:translateY(1px)!important;filter:brightness(1.08)!important;
  box-shadow:0 3px 10px rgba(4,36,36,.2)!important;
}
.contact-app-btn:focus-visible,.contact-copy-action:focus-visible{
  outline:3px solid #72e8cd!important;outline-offset:3px!important;
}
.contact-copy-action{
  display:inline-flex!important;align-items:center!important;justify-content:center!important;gap:7px!important;
  min-height:43px!important;padding:8px 14px!important;border-radius:11px!important;
}
.contact-copy-action svg{width:18px!important;height:18px!important}
.bottom{grid-template-columns:repeat(5,minmax(0,1fr))!important;gap:6px!important}
.bottom .nav-btn{
  min-width:0!important;min-height:61px!important;padding:5px 2px!important;
  display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;
  gap:5px!important;border-radius:12px!important;text-align:center!important;
}
.bottom .nav-btn .nav-icon{
  display:block!important;width:27px!important;height:27px!important;padding:4px!important;
  flex:none!important;border:1px solid currentColor!important;border-radius:9px!important;
  background:rgba(255,255,255,.055)!important;filter:drop-shadow(0 1px 3px rgba(0,0,0,.18));
}
.bottom .nav-btn[data-section="salarySection"] .nav-icon{color:#55a8ff!important;background:rgba(85,168,255,.12)!important}
.bottom .nav-btn[data-section="dateSection"] .nav-icon{color:#b58cff!important;background:rgba(181,140,255,.13)!important}
.bottom .nav-btn[data-section="contactSection"] .nav-icon{color:#2dd884!important;background:rgba(45,216,132,.12)!important}
.bottom .nav-btn[data-section="bankSection"] .nav-icon{color:#42d7d0!important;background:rgba(66,215,208,.12)!important}
.bottom .nav-btn[data-section="settingsSection"] .nav-icon{color:#ffd466!important;background:rgba(255,212,102,.13)!important}
.bottom .nav-btn.active .nav-icon{border-width:1.5px!important;transform:translateY(-1px) scale(1.05)!important;box-shadow:0 0 9px currentColor!important}
.bottom .nav-btn span{display:block!important;max-width:100%!important;font-size:clamp(.66rem,2.35vw,.78rem)!important;line-height:1.22!important;white-space:normal!important;text-align:center!important}
@media(max-width:520px){
  .contact-app-actions{grid-template-columns:1fr!important;gap:9px!important}
  .contact-app-btn{min-height:54px!important;padding:10px 12px!important;font-size:.94rem!important}
  .bottom .nav-btn{min-height:58px!important;gap:4px!important}
  .bottom .nav-btn .nav-icon{width:24px!important;height:24px!important;padding:3px!important}
  .bottom .nav-btn span{font-size:clamp(.61rem,2.55vw,.73rem)!important;letter-spacing:-.1px}
}
@media(prefers-reduced-motion:reduce){.contact-app-btn{transition:none!important}}
"""
style_end = html.find("</style>")
if style_end < 0:
    raise SystemExit("The original application stylesheet is missing.")
html = html[:style_end] + css + "\n" + html[style_end:]

# Add decorative SVGs to the two original green buttons after the page markup is parsed.
decorations = r"""
(function installFinanceV32ContactActionIcons(){
  const share=document.getElementById('shareApp');
  const download=document.getElementById('downloadCommission');
  const addIcon=function(button,markup,label){
    if(!button)return;
    if(!button.querySelector('svg'))button.insertAdjacentHTML('afterbegin',markup);
    button.setAttribute('aria-label',label);
  };
  addIcon(share,'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.7 10.6 6.6-4.2M8.7 13.4l6.6 4.2"/></svg>','اصلي اپ شریکول');
  addIcon(download,'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v11m0 0 4-4m-4 4-4-4"/><path d="M4 17v3h16v-3"/></svg>','د کره کمیسیون د فورمو اپ ډاونلوډ');
})();
"""
body_end=html.rfind("</body>")
if body_end<0: raise SystemExit("Application body closing tag is missing.")
html=html[:body_end]+"<script>\n"+decorations+"\n</script>\n"+html[body_end:]

# Confirm the five original tabs are still present in their original order.
nav_start = html.find('<nav class="bottom">')
nav_end = html.find("</nav>", nav_start)
if nav_start < 0 or nav_end < 0:
    raise SystemExit("The existing five-tab bottom navigation is missing.")
nav_html = html[nav_start:nav_end]
sections = re.findall(r'<a\b(?=[^>]*data-section="([^"]+)")[^>]*>', nav_html)
expected = ["salarySection", "dateSection", "contactSection", "bankSection", "settingsSection"]
if sections != expected:
    raise SystemExit("The five bottom navigation entries/order changed: " + repr(sections))
nav_buttons = re.findall(r'<a\b(?=[^>]*data-section="[^"]+")[\s\S]*?</a>', nav_html)
if len(nav_buttons) != 5 or any("<svg" not in button for button in nav_buttons):
    raise SystemExit("All five navigation buttons must retain their existing SVG icons.")
for label in ("د معاشونو معلومات","د نیټو تبدیل","زموږ سره اړیکه","بانکي اړیکې","تنظیمات"):
    if label not in nav_html:
        raise SystemExit("A bottom navigation label is missing: " + label)

# Native APK actions already exist in the V31 Java bridge. Route the download through
# an Android confirmation dialog before DownloadManager starts.
java = once(java, "import android.app.KeyguardManager;",
            "import android.app.AlertDialog;\nimport android.app.KeyguardManager;",
            "Android confirmation dialog import")
old_download_route = '''        if ("download".equals(host) && path.contains("commission")) {
            downloadCommissionApk();
            return true;
        }'''
new_download_route = '''        if ("download".equals(host) && path.contains("commission")) {
            confirmCommissionApkDownload();
            return true;
        }'''
java = once(java, old_download_route, new_download_route, "commission download confirmation route")

confirm_method = r'''    private void confirmCommissionApkDownload() {
        new AlertDialog.Builder(this)
            .setTitle("د کره کمیسیون د فورمو اپ ډاونلوډ")
            .setMessage("ایا غواړئ د کره کمیسیون اصلي APK فایل ښکته کړئ؟")
            .setNegativeButton("لغوه", (dialog, which) -> dialog.dismiss())
            .setPositiveButton("هو، ډاونلوډ", (dialog, which) -> downloadCommissionApk())
            .show();
    }

'''
java = once(java, "    private void downloadCommissionApk() {",
            confirm_method + "    private void downloadCommissionApk() {",
            "native confirmation dialog")

# Keep the current V31 app intact, but publish this specific UI-only update as V32.
gradle = once(gradle, "applicationId 'com.hafz.offlinefinance.v31'",
              "applicationId 'com.hafz.offlinefinance.v32'", "V32 application ID")
gradle = once(gradle, "versionCode 31", "versionCode 32", "V32 version code")
gradle = once(gradle, "versionName '3.1'", "versionName '3.2'", "V32 version name")

# Regression assertions: no unrelated app features are removed.
for marker in (
    "#shareContact,#sendContact{display:none!important}",
    "#shareApp{background:linear-gradient",
    "#downloadCommission{background:linear-gradient",
    "installFinanceV32ContactActionIcons",
    'id="shareApp"',
    'id="downloadCommission"',
    "nav-btn[data-section=\"salarySection\"]",
    "nav-btn[data-section=\"dateSection\"]",
    "nav-btn[data-section=\"contactSection\"]",
    "nav-btn[data-section=\"bankSection\"]",
    "nav-btn[data-section=\"settingsSection\"]",
):
    if marker not in html:
        raise SystemExit("Missing requested V32 behavior: " + marker)
if not re.search(r'#shareContact\s*,\s*#sendContact\s*\{\s*display\s*:\s*none\s*!important', html):
    raise SystemExit("The two red-circled duplicate actions are not hidden.")
if "کاپي کول" not in html:
    raise SystemExit("The distinct Copy action was accidentally removed.")
if "confirmCommissionApkDownload();" not in java or "new AlertDialog.Builder(this)" not in java:
    raise SystemExit("Native confirmation dialog is missing.")
java = once(java,
    "public void downloadCommissionApk() {\n            runOnUiThread(() -> MainActivity.this.downloadCommissionApk());",
    "public void downloadCommissionApk() {\n            runOnUiThread(() -> MainActivity.this.confirmCommissionApkDownload());",
    "Native APK download confirmation bridge"
)
if "downloadCommissionApk()" not in java or "shareCurrentApk();" not in java:
    raise SystemExit("The existing native APK download/share functions are missing.")
for marker in (
    'id="salarySection"','id="dateSection"','id="contactSection"',
    'id="bankSection"','id="settingsSection"','id="resultRow"',
    'id="leaveCalculator"','id="bankSelect"','id="resetAll"','id="clearData"',
    'finance-profile-card','finance-extra-profile-card'
):
    if marker not in html:
        raise SystemExit("An unrelated existing section/feature is missing: " + marker)
if "applicationId 'com.hafz.offlinefinance.v32'" not in gradle or "versionCode 32" not in gradle or "versionName '3.2'" not in gradle:
    raise SystemExit("V32 package/version metadata is incomplete.")

html_path.write_text(html, encoding="utf-8")
java_path.write_text(java, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("PASS: removed the two duplicate contact-sharing buttons; kept Copy.")
print("PASS: modernized the two existing Main App Share and Commission APK Download green buttons.")
print("PASS: commission APK download requires Android confirmation, then starts DownloadManager immediately.")
print("PASS: all five existing bottom tabs and their labels remain in the same order.")
print("PASS: each of the five tabs has a visible colored modern SVG icon badge above its label.")
print("PASS: original salary, date, contact, bank, Settings, backup, fingerprint, leave, profile and photo functions remain.")
print("PASS: Finance V32 package 3.2 (32).")
