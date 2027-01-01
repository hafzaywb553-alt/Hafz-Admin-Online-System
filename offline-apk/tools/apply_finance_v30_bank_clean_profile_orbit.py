from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
html_path = root / "app" / "src" / "main" / "assets" / "index.html"
gradle_path = root / "app" / "build.gradle"

html = html_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

if "Finance V30: clean bank page and animated profile orbit" in html:
    raise SystemExit("Finance V30 patch is already applied.")

def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return source.replace(old, new, 1)

# Remove the full security notice from the visible bank page only.
bank_start = html.find('<section id="bankSection"')
if bank_start < 0:
    raise SystemExit("The V28 bank section is missing.")
bank_end = html.find("</section>", bank_start)
if bank_end < 0:
    raise SystemExit("The bank section closing tag is missing.")
bank_html = html[bank_start:bank_end]
bank_notice_pattern = re.compile(r'\s*<div class="notice bank-notice">[\s\S]*?</div>\s*')
bank_html, removed = bank_notice_pattern.subn("\n", bank_html, count=1)
if removed != 1:
    raise SystemExit(f"Expected one bank-page security notice, removed {removed}.")
html = html[:bank_start] + bank_html + html[bank_end:]

# The security notice remains available in the Settings Help modal, as previously requested.
if "const securityBody=" not in html or "openHelpModal(trigger)" not in html:
    raise SystemExit("The existing Settings Help topic was not preserved.")

old_profile_css = r"""
/* Finance V29: profile image below the print/file and backup controls. */
.finance-profile-card{
  display:flex;justify-content:center;align-items:center;
  width:100%;margin:14px auto 8px;padding:14px 10px;
  box-sizing:border-box;text-align:center;
}
.finance-profile-card img{
  display:block;width:132px;height:144px;max-width:42vw;
  object-fit:cover;object-position:center 30%;
  border-radius:50%;border:3px solid rgba(85,199,232,.7);
  box-shadow:0 5px 18px rgba(0,0,0,.22);
}
.bank-security-help-trigger{cursor:pointer}
"""
new_profile_css = r"""
/* Finance V30: clean bank page and animated profile orbit. */
/* Softly animated colored halo and orbiting golden particles. */
.finance-profile-card{
  position:relative;isolation:isolate;
  display:flex;justify-content:center;align-items:center;
  width:214px;height:214px;max-width:64vw;max-height:64vw;
  margin:18px auto 12px;padding:0;
  box-sizing:border-box;text-align:center;border-radius:50%;
  background:radial-gradient(circle,rgba(45,112,160,.12) 0%,rgba(8,24,48,.02) 66%,transparent 72%);
}
.finance-profile-card::before{
  content:"";position:absolute;inset:5px;border-radius:50%;
  border:3px dashed #55c7e8;
  border-top-color:#f7d36a;border-right-color:#9a79ed;
  box-shadow:0 0 9px rgba(85,199,232,.65),inset 0 0 10px rgba(247,211,106,.16);
  animation:financeV30HaloRotate 13s linear infinite;
  pointer-events:none;
}
.finance-profile-card::after{
  content:"";position:absolute;inset:0;border-radius:50%;pointer-events:none;
  background:
    radial-gradient(circle,#ffe7a0 0 2px,transparent 3px) 50% 1%/8px 8px no-repeat,
    radial-gradient(circle,#ffd45c 0 2px,transparent 3px) 91% 18%/8px 8px no-repeat,
    radial-gradient(circle,#fff0bd 0 1.8px,transparent 3px) 99% 51%/7px 7px no-repeat,
    radial-gradient(circle,#d9b45b 0 2px,transparent 3px) 82% 88%/8px 8px no-repeat,
    radial-gradient(circle,#ffe7a0 0 2px,transparent 3px) 50% 99%/8px 8px no-repeat,
    radial-gradient(circle,#ffd45c 0 2px,transparent 3px) 9% 82%/8px 8px no-repeat,
    radial-gradient(circle,#fff0bd 0 1.8px,transparent 3px) 1% 49%/7px 7px no-repeat,
    radial-gradient(circle,#d9b45b 0 2px,transparent 3px) 18% 12%/8px 8px no-repeat;
  filter:drop-shadow(0 0 4px rgba(255,211,95,.85));
  animation:financeV30GoldOrbit 19s linear infinite;
}
.finance-profile-card img{
  position:relative;z-index:1;display:block;
  width:138px;height:138px;max-width:43vw;max-height:43vw;
  object-fit:cover;object-position:center 30%;
  border-radius:50%;border:4px solid rgba(232,202,126,.92);
  box-shadow:0 0 10px rgba(85,199,232,.65),0 0 22px rgba(154,121,237,.36),0 0 30px rgba(247,211,106,.2);
  animation:financeV30PhotoGlow 3.8s ease-in-out infinite alternate;
}
@keyframes financeV30HaloRotate{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes financeV30GoldOrbit{from{transform:rotate(0deg)}to{transform:rotate(-360deg)}}
@keyframes financeV30PhotoGlow{
  from{box-shadow:0 0 8px rgba(85,199,232,.48),0 0 15px rgba(154,121,237,.25),0 0 22px rgba(247,211,106,.14)}
  to{box-shadow:0 0 14px rgba(85,199,232,.9),0 0 26px rgba(154,121,237,.55),0 0 34px rgba(247,211,106,.38)}
}
.bank-security-help-trigger{cursor:pointer}
@media(prefers-reduced-motion:reduce){
  .finance-profile-card::before,.finance-profile-card::after,.finance-profile-card img{animation:none!important}
}
"""
html = replace_once(html, old_profile_css, new_profile_css, "V30 profile animation styles")

# Give this build its own Android package/version; the earlier V29 install remains recoverable.
gradle = replace_once(gradle, "applicationId 'com.hafz.offlinefinance.v29'", "applicationId 'com.hafz.offlinefinance.v30'", "V30 application ID")
gradle = replace_once(gradle, "versionCode 29", "versionCode 30", "V30 version code")
gradle = replace_once(gradle, "versionName '2.9'", "versionName '3.0'", "V30 version name")

for required in (
    "Finance V30: clean bank page and animated profile orbit",
    "financeV30HaloRotate",
    "financeV30GoldOrbit",
    "financeV30PhotoGlow",
    "radial-gradient(circle,#ffd45c",
    "const securityBody=",
    "bank-security-help-trigger",
    "photo.src='profile.jpg'",
    "id=\"bankSection\"",
):
    if required not in html:
        raise SystemExit("Missing V30 feature: " + required)
if 'class="notice bank-notice"' in html[bank_start:html.find("</section>", bank_start)]:
    raise SystemExit("The bank security notice is still visible inside the bank page.")
if "applicationId 'com.hafz.offlinefinance.v30'" not in gradle:
    raise SystemExit("V30 application ID was not applied.")
if "versionCode 30" not in gradle or "versionName '3.0'" not in gradle:
    raise SystemExit("V30 version metadata was not applied.")

html_path.write_text(html, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("PASS: removed the complete security notice from the bank page.")
print("PASS: preserved the same security help topic in Settings.")
print("PASS: profile photo now has automatic colored halo rotation and orbiting gold particles.")
print("PASS: V30 package/version metadata.")
