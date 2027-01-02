from pathlib import Path
import re
import shutil

from PIL import Image, ImageOps

root = Path(__file__).resolve().parents[1]
assets = root / "app/src/main/assets"
html_path = assets / "index.html"
photo_path = assets / "profile-extra.jpg"
html = html_path.read_text(encoding="utf-8")
gradle_path = root / "app/build.gradle"
gradle = gradle_path.read_text(encoding="utf-8")

if "Finance V33: Full HD profile, central animated avatar and global Settings" in html:
    raise SystemExit("Finance V33 patch is already applied.")

# Retain an untouched copy of the supplied photo inside the APK assets, then
# create a high-resolution version using high-quality resampling without cropping.
if not photo_path.is_file() or photo_path.stat().st_size < 5000:
    raise SystemExit("The original V31 second profile photo is missing.")
source_path = assets / "profile-extra-original.jpg"
if not source_path.exists():
    shutil.copy2(photo_path, source_path)

with Image.open(source_path) as opened:
    image = ImageOps.exif_transpose(opened).convert("RGB")
    original_size = image.size
    longest = max(image.size)
    if longest != 1920:
        target = (max(1, round(image.width * 1920 / longest)),
                  max(1, round(image.height * 1920 / longest)))
        image = image.resize(target, Image.Resampling.LANCZOS)
    image.save(photo_path, "JPEG", quality=96, subsampling=0, optimize=True, progressive=True)

with Image.open(photo_path) as verified:
    if max(verified.size) != 1920:
        raise SystemExit("The Full HD photo did not reach a 1920-pixel long edge.")
    if verified.width < 1080 or verified.height < 1080:
        raise SystemExit("The high-resolution portrait dimensions are unexpectedly small.")

# Preserve the complete second photo in Settings; display it without cropping.
photo_css = r"""
/* Finance V33: retain the complete high-resolution second profile photo. */
.finance-extra-profile-card{
  width:100%!important;max-width:560px!important;margin:22px auto 12px!important;
  padding:18px 14px 20px!important;overflow:visible!important;
}
.finance-extra-photo-stage{
  width:min(360px,86vw)!important;max-width:100%!important;margin:5px auto!important;
  padding:8px!important;border-radius:28px!important;
}
.finance-extra-photo-stage img{
  display:block!important;width:100%!important;height:auto!important;aspect-ratio:1/1!important;
  object-fit:contain!important;object-position:center center!important;
  image-rendering:auto!important;background:#071631!important;
  border-radius:20px!important;
}
"""

# Put the owner photo in the center (third) navigation slot. The image itself
# remains still; only the surrounding luminous rays rotate and pulse.
nav_css = r"""
/* Finance V33: center profile-avatar badge with animated light rays. */
.nav-profile-avatar{
  position:relative!important;display:inline-flex!important;align-items:center!important;
  justify-content:center!important;isolation:isolate!important;overflow:visible!important;
  width:35px!important;height:35px!important;flex:none!important;padding:3px!important;
  border:1px solid rgba(111,225,255,.62)!important;border-radius:50%!important;
  background:#071631!important;box-shadow:0 0 8px rgba(75,211,255,.38)!important;
}
.nav-profile-avatar::before{
  content:""!important;position:absolute!important;z-index:-2!important;inset:-6px!important;
  border-radius:50%!important;
  background:conic-gradient(from 0deg,transparent 0 7%,#38d8ff 10%,transparent 16% 24%,
    #a879ff 28%,transparent 34% 43%,#4be0ae 48%,transparent 55% 65%,
    #ffd56d 70%,transparent 77% 88%,#38d8ff 93%,transparent 100%)!important;
  filter:drop-shadow(0 0 4px rgba(88,215,255,.72))!important;
  animation:financeV33RaysRotate 8s linear infinite!important;
}
.nav-profile-avatar::after{
  content:""!important;position:absolute!important;z-index:-1!important;inset:-3px!important;
  border:1px solid rgba(119,225,255,.75)!important;border-radius:50%!important;
  box-shadow:0 0 7px rgba(83,219,255,.58),inset 0 0 6px rgba(83,219,255,.22)!important;
  animation:financeV33RaysPulse 2.6s ease-in-out infinite!important;
}
.nav-profile-avatar img{
  position:relative!important;z-index:2!important;display:block!important;
  width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;
  object-fit:cover!important;object-position:center center!important;border-radius:50%!important;
  border:1px solid rgba(255,255,255,.9)!important;box-shadow:0 0 5px rgba(0,0,0,.48)!important;
  transform:none!important;animation:none!important;
}
.nav-btn.nav-profile-active .nav-profile-avatar{
  border-color:#fff!important;box-shadow:0 0 10px rgba(83,219,255,.72)!important;
}
@keyframes financeV33RaysRotate{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes financeV33RaysPulse{0%,100%{opacity:.62;transform:scale(.98)}50%{opacity:1;transform:scale(1.06)}}
@media(prefers-reduced-motion:reduce){
  .nav-profile-avatar::before,.nav-profile-avatar::after{animation:none!important}
}
"""

# Make Settings variables govern every visible section, including fixed header,
# bottom navigation, cards, controls, summary values and tables.
global_css = r"""
/* Finance V33: one Settings palette is applied to every section and shared shell. */
html,body,.app,.main,.header,.bottom,
#salarySection,#dateSection,#contactSection,#bankSection,#settingsSection{
  color:var(--text)!important;background-color:var(--bg);
}
.header,.bottom{
  background:var(--panel)!important;border-color:var(--border)!important;
}
.card,.settings-group,.contact-card,.kpi,.security-status{
  color:var(--text)!important;background:var(--panel)!important;
  border-color:var(--border)!important;border-radius:var(--radius)!important;
}
input,select,textarea,.range output{
  color:var(--text)!important;background:var(--field)!important;
  border-color:var(--border)!important;border-radius:var(--radius)!important;
  font-size:var(--fontSize)!important;font-weight:var(--weight)!important;
  min-height:var(--fieldH)!important;
}
table{color:var(--text)!important;border-color:var(--border)!important}
th{color:var(--text)!important;background:var(--tableHead)!important;border-color:var(--border)!important}
td{color:var(--text)!important;border-color:var(--border)!important}
td.num-cell,.number,.readonly{font-weight:900!important}
.header-title p,.muted,.contact-card small,.range output{color:var(--muted)!important}
.nav-btn{color:var(--muted)!important;border-color:transparent!important}
.nav-btn.active{
  color:var(--text)!important;background:var(--field)!important;
  border-color:var(--accent)!important;
}
.btn.primary{background:var(--accent)!important;color:var(--text)!important}
.btn.ghost{background:var(--field)!important;color:var(--text)!important;border-color:var(--border)!important}
.btn.ok{background:var(--ok)!important}
.notice{color:var(--text)!important;border-color:var(--border)!important}
.swatch{color:var(--text)!important;background:var(--field)!important;border-color:var(--border)!important}
.section-icon{color:var(--accent)}
body.light-ui{color-scheme:light}
.light-ui .header,.light-ui .bottom{background:var(--panel)!important}
"""

style_end = html.find("</style>")
if style_end < 0:
    raise SystemExit("The original Finance stylesheet is missing.")
html = html[:style_end] + "/* Finance V33: Full HD profile, central animated avatar and global Settings */\n" + photo_css + "\n" + nav_css + "\n" + global_css + "\n" + html[style_end:]

# Existing light-mode CSS used fixed values on body, overriding user color settings.
# Remove those fixed values and make the active Settings palette authoritative.
old_light = ".light-ui{--bg:#f3f7fb;--panel:#fff;--field:#fff;--text:#102238;--muted:#587087;--border:#c7d7e8;--tableHead:#cfe1f3}"
if old_light not in html:
    raise SystemExit("The original light-mode fixed palette anchor changed.")
html = html.replace(old_light, ".light-ui{color-scheme:light}", 1)

old_apply = """function applySettings(){
  document.documentElement.style.setProperty('--accent',settings.accent);document.documentElement.style.setProperty('--field',settings.field);document.documentElement.style.setProperty('--text',settings.textColor);document.documentElement.style.setProperty('--num',settings.numberColor);document.documentElement.style.setProperty('--bg',settings.bg);document.documentElement.style.setProperty('--panel',settings.panel);document.documentElement.style.setProperty('--tableHead',settings.header);
  document.documentElement.style.setProperty('--fontSize',settings.fontSize+'px');document.documentElement.style.setProperty('--fieldH',settings.fieldSize+'px');document.documentElement.style.setProperty('--radius',settings.radius+'px');document.documentElement.style.setProperty('--weight',settings.weight);
  document.body.classList.toggle('light-ui',settings.theme==='light');
  $('lang').value=settings.lang;$('theme').value=settings.theme;$('fontSize').value=settings.fontSize;$('fieldSize').value=settings.fieldSize;$('weight').value=settings.weight;$('radius').value=settings.radius;
  $('accent').value=settings.accent;$('field').value=settings.field;$('textColor').value=settings.textColor;$('numberColor').value=settings.numberColor;$('bgColor').value=settings.bg;$('panelColor').value=settings.panel;$('headerColor').value=settings.header;
  $('fontSizeOut').textContent=settings.fontSize;$('fieldSizeOut').textContent=settings.fieldSize;$('radiusOut').textContent=settings.radius;
  saveSet();
}"""
new_apply = """function applySettings(){
  const light=settings.theme==='light';
  const defaults={bg:'#071631',panel:'#0d2442',field:'#061326',textColor:'#f4f8ff',header:'#164b7d',muted:'#adbed2'};
  const lightDefaults={bg:'#f3f7fb',panel:'#ffffff',field:'#ffffff',textColor:'#102238',header:'#cfe1f3',muted:'#587087'};
  const effective={accent:settings.accent,field:settings.field,textColor:settings.textColor,numberColor:settings.numberColor,bg:settings.bg,panel:settings.panel,header:settings.header,fontSize:settings.fontSize,fieldSize:settings.fieldSize,radius:settings.radius,weight:settings.weight};
  if(light){Object.keys(lightDefaults).forEach(k=>{if(k==='muted')return;if(effective[k]===defaults[k])effective[k]=lightDefaults[k]});}
  const vars={'--accent':effective.accent,'--field':effective.field,'--text':effective.textColor,'--num':effective.numberColor,'--bg':effective.bg,'--panel':effective.panel,'--tableHead':effective.header,'--muted':light&&settings.bg===defaults.bg?lightDefaults.muted:'#adbed2','--fontSize':effective.fontSize+'px','--fieldH':effective.fieldSize+'px','--radius':effective.radius+'px','--weight':effective.weight};
  Object.keys(vars).forEach(key=>{document.documentElement.style.setProperty(key,vars[key]);document.body.style.setProperty(key,vars[key]);});
  document.body.classList.toggle('light-ui',light);
  $('lang').value=settings.lang;$('theme').value=settings.theme;$('fontSize').value=settings.fontSize;$('fieldSize').value=settings.fieldSize;$('weight').value=settings.weight;$('radius').value=settings.radius;
  $('accent').value=effective.accent;$('field').value=effective.field;$('textColor').value=effective.textColor;$('numberColor').value=effective.numberColor;$('bgColor').value=effective.bg;$('panelColor').value=effective.panel;$('headerColor').value=effective.header;
  $('fontSizeOut').textContent=settings.fontSize;$('fieldSizeOut').textContent=settings.fieldSize;$('radiusOut').textContent=settings.radius;
  document.querySelectorAll('#salarySection,#dateSection,#contactSection,#bankSection,#settingsSection').forEach(section=>section.dataset.settingsApplied='true');
  saveSet();
}"""
apply_pattern = r"function applySettings\(\)\s*\{[\s\S]*?(?=\nfunction applyLang\(\)\s*\{)"
html, apply_count = re.subn(apply_pattern, lambda _match: new_apply, html, count=1)
if apply_count != 1:
    raise SystemExit(f"Expected to replace one applySettings() function; found {apply_count}.")

nav_script = r"""
// Finance V33: show the supplied still profile photo in the center tab.
(function installFinanceV33CenterProfileAvatar(){
  const nav=document.querySelector('nav.bottom');
  if(!nav)throw new Error('Finance V33: bottom navigation is missing.');
  const items=Array.from(nav.querySelectorAll('.nav-btn[data-section]'));
  const expected=['salarySection','dateSection','contactSection','bankSection','settingsSection'];
  const actual=items.map(item=>item.getAttribute('data-section'));
  if(actual.length!==5||actual.some((value,index)=>value!==expected[index])){
    throw new Error('Finance V33: the five original navigation slots/order changed: '+actual.join(','));
  }
  const center=items[2];
  const oldIcon=center.querySelector('svg.nav-icon');
  if(!oldIcon)throw new Error('Finance V33: the center tab icon is missing.');
  const avatar=document.createElement('span');
  avatar.className='nav-icon nav-profile-avatar';
  avatar.setAttribute('role','img');
  avatar.setAttribute('aria-label','د جوړونکي انځور');
  const image=document.createElement('img');
  image.src='profile-extra.jpg';
  image.alt='د جوړونکي انځور';
  image.draggable=false;
  avatar.appendChild(image);
  oldIcon.replaceWith(avatar);
  center.classList.add('nav-profile-active');
  image.addEventListener('error',function(){throw new Error('Finance V33: the HD profile photo could not be loaded.');});
})();
"""
body_end=html.rfind("</body>")
if body_end<0:
    raise SystemExit("The original Finance app body closing tag is missing.")
html=html[:body_end]+'<script>\n'+nav_script+'\n</script>\n'+html[body_end:]

# Move to V33 without changing any other Android code.
def replace_once(source, old, new, label):
    count=source.count(old)
    if count!=1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return source.replace(old,new,1)

gradle=replace_once(gradle,"applicationId 'com.hafz.offlinefinance.v32'","applicationId 'com.hafz.offlinefinance.v33'","V33 application ID")
gradle=replace_once(gradle,"versionCode 32","versionCode 33","V33 version code")
gradle=replace_once(gradle,"versionName '3.2'","versionName '3.3'","V33 version name")

for marker in (
    "Finance V33: Full HD profile, central animated avatar and global Settings",
    "profile-extra.jpg",
    "Finance V33: center profile-avatar badge with animated light rays",
    "financeV33RaysRotate",
    "nav-profile-avatar img",
    "object-fit:contain!important",
    "document.querySelectorAll('#salarySection,#dateSection,#contactSection,#bankSection,#settingsSection')",
    "document.body.style.setProperty",
):
    if marker not in html:
        raise SystemExit("Missing V33 functionality: "+marker)

if "applicationId 'com.hafz.offlinefinance.v33'" not in gradle or "versionCode 33" not in gradle or "versionName '3.3'" not in gradle:
    raise SystemExit("V33 package/version metadata is incomplete.")

html_path.write_text(html,encoding="utf-8")
gradle_path.write_text(gradle,encoding="utf-8")
print(f"PASS: original second photo backed up untouched; source resolution was {original_size[0]}x{original_size[1]}.")
print(f"PASS: profile-extra.jpg exported at {Image.open(photo_path).size[0]}x{Image.open(photo_path).size[1]} Full HD long-edge resolution.")
print("PASS: complete photo remains uncropped in Settings.")
print("PASS: the center (third) of five tabs contains the still profile photo with rotating/pulsing light rays around it.")
print("PASS: photo itself has no rotation animation.")
print("PASS: Settings CSS variables are applied to root, body and all five sections.")
print("PASS: light mode no longer overrides chosen custom colors; header, nav, cards, controls and tables use Settings variables.")
print("PASS: Finance V33 package/version metadata.")
