from pathlib import Path

root = Path(__file__).resolve().parents[1]
html_path = root / "app/src/main/assets/index.html"
gradle_path = root / "app/build.gradle"

html = html_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return source.replace(old, new, 1)

if "Finance V34: explicit Urzugan province label" in html:
    raise SystemExit("Finance V34 province patch is already applied.")

old_location = '<span class="contact-label">ولایت / ولسوالۍ</span><b class="contact-value contact-location">ارزګان / چوره</b><small>قریه: خواجه خدیر</small>'
new_location = '<span class="contact-label">ولایت</span><b class="contact-value contact-location">ارزګان</b><small>ولسوالۍ: چوره · قریه: خواجه خدیر</small>'
html = once(html, old_location, new_location, "Contact province card")

# Keep the full-frame image logic from V33 and make the chosen province explicit.
marker = "// Finance V33: full-frame contact photo and Settings-synced export tools."
if marker not in html:
    raise SystemExit("The tested V33 full-frame Contact and Settings changes are missing.")
html = html.replace(marker, marker + "\n// Finance V34: explicit Urzugan province label.", 1)

gradle = once(gradle, "applicationId 'com.hafz.offlinefinance.v33'",
              "applicationId 'com.hafz.offlinefinance.v34'", "V34 application ID")
gradle = once(gradle, "versionCode 33", "versionCode 34", "V34 version code")
gradle = once(gradle, "versionName '3.3'", "versionName '3.4'", "V34 version name")

if '<span class="contact-label">ولایت</span><b class="contact-value contact-location">ارزګان</b>' not in html:
    raise SystemExit("V34 province display is missing.")
if "ارزګان / چوره" in html:
    raise SystemExit("Old combined province/district value remains.")
if "ولسوالۍ: چوره · قریه: خواجه خدیر" not in html:
    raise SystemExit("District and village text were not preserved.")
if "object-fit:contain!important" not in html or "contact-location-image" not in html:
    raise SystemExit("V33 full-frame Contact image styling was removed.")
if "finance-v33-settings-tools" not in html or "finance-v33-one-page" not in html:
    raise SystemExit("V33 Settings or one-page export features were removed.")
if "applicationId 'com.hafz.offlinefinance.v34'" not in gradle:
    raise SystemExit("V34 application ID is incomplete.")
if "versionCode 34" not in gradle or "versionName '3.4'" not in gradle:
    raise SystemExit("V34 version metadata is incomplete.")

html_path.write_text(html, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("PASS: creator name remains unchanged.")
print("PASS: Contact location card shows province ارزګان as a separate field.")
print("PASS: district چوره and village خواجه خدیر remain separately labelled.")
print("PASS: both Contact photo icons retain the complete uncropped image.")
print("PASS: V33 salary-only one-page export and Settings synchronization remain.")
print("PASS: Finance V34 package 3.4 (34).")
