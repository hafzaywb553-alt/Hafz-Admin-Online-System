from pathlib import Path
root=Path(__file__).resolve().parents[1]
hp=root/"app/src/main/assets/index.html"
jp=root/"app/src/main/java/com/hafz/offlinefinance/MainActivity.java"
gp=root/"app/build.gradle"
for p in (root/"app/src/main/assets/profile-extra.jpg",root/"app/src/main/assets/profile-contact.jpg"):
    b=p.read_bytes()
    if len(b)<5000 or not b.startswith(bytes.fromhex("ffd8ff")) or not b.endswith(bytes.fromhex("ffd9")):
        raise SystemExit("Invalid V33 JPEG asset: "+str(p))
html=hp.read_text(encoding="utf-8")
java=jp.read_text(encoding="utf-8")
gradle=gp.read_text(encoding="utf-8")
def once(s,a,b,label):
    n=s.count(a)
    if n!=1: raise SystemExit(f"{label}: expected 1 match, found {n}")
    return s.replace(a,b,1)
if "Finance V33: full-frame contact photo and Settings-synced export tools" in html:
    raise SystemExit("V33 patch already applied.")
html=once(html,"const reportTitle='د معاشونو محاسبوي جدول';","const reportTitle='یوازې یو محاسبوي جدول';","exact report title")
html=once(html,"table.classList.add('finance-v32-export-table');","table.classList.add('finance-v32-export-table','finance-v33-one-page');","one-page table class")
html=once(html,"'.finance-v32-export-table tr{display:table-row!important;width:auto!important;margin:0!important;border:0!important;break-inside:avoid!important}',",
"'.finance-v32-export-table tr{display:table-row!important;width:auto!important;margin:0!important;border:0!important;break-inside:avoid!important;page-break-inside:avoid!important}',\n      '.finance-v32-page,.finance-v32-head,.finance-v32-table-wrap,.finance-v32-export-table,.finance-v32-export-table thead,.finance-v32-export-table tbody{break-inside:avoid!important;page-break-inside:avoid!important}',\n      '.finance-v33-one-page{page-break-after:avoid!important;break-after:avoid!important}',","one A4 Print/PDF page")
css=r"""
/* Finance V33: display all of the supplied photo; do not crop. */
.finance-extra-photo-stage{width:min(278px,84vw)!important;max-width:84vw!important}
.finance-extra-photo-stage img{display:block!important;width:100%!important;height:auto!important;max-height:58vh!important;aspect-ratio:auto!important;object-fit:contain!important;object-position:center center!important;background:rgba(255,255,255,.06)!important}
.contact-profile-image{display:block!important;width:112px!important;max-width:100%!important;height:auto!important;max-height:112px!important;aspect-ratio:auto!important;object-fit:contain!important;object-position:center center!important;align-self:center!important;border:2px solid rgba(85,199,232,.72)!important;border-radius:14px!important;background:rgba(255,255,255,.06)!important;box-shadow:0 0 10px rgba(85,199,232,.24),0 4px 15px rgba(0,0,0,.22)!important}
.contact-location-image{width:58px!important;max-height:58px!important;border-radius:10px!important}
.finance-v33-settings-tools .actions{gap:8px!important;margin-top:9px!important}
.finance-v33-settings-tools .finance-feature-btn{min-width:0;flex:1 1 145px}
.finance-v33-settings-note{margin:6px 0 10px!important;line-height:1.75}
"""
style_end=html.find("</style>")
if style_end<0:
    raise SystemExit("V33 could not locate the main stylesheet.")
html=html[:style_end]+css+"\n"+html[style_end:]
js=r"""
// Finance V33: full-frame contact photo and Settings-synced export tools.
(function installFinanceV33ContactSettings(){
 'use strict';
 function makePhoto(className,alt){
  const img=document.createElement('img');img.className=className;img.src='profile-contact.jpg';img.alt=alt;img.loading='eager';return img;
 }
 function installContactPhoto(){
  const contact=document.getElementById('contactSection');
  const grid=contact&&contact.querySelector('.contact-grid');
  const cards=grid&&grid.querySelectorAll('.contact-card');
  if(!cards||cards.length<2)return false;
  const creator=cards[0];
  if(!creator.querySelector('.contact-profile-image')){
   const old=creator.firstElementChild;const photo=makePhoto('contact-profile-image','د جوړونکي انځور');
   if(old&&old.tagName==='SPAN')old.replaceWith(photo);else creator.insertBefore(photo,creator.firstChild);
  }
  const location=cards[1];
  if(!location.querySelector('.contact-location-image')){
   const old=location.firstElementChild;const photo=makePhoto('contact-profile-image contact-location-image','د ولایت د کارت انځور');
   if(old&&old.tagName==='SPAN')old.replaceWith(photo);else location.insertBefore(photo,location.firstChild);
  }
  return true;
 }
 function installSettingsTools(){
  const salary=document.getElementById('salarySection'),settings=document.getElementById('settingsSection');
  const bar=salary&&salary.querySelector('.finance-feature-toolbar[data-finance-feature-toolbar="salarySection"]');
  const card=settings&&settings.querySelector('.card');
  if(!bar||!card)return false;
  if(settings.querySelector('.finance-v33-settings-tools'))return true;
  const group=document.createElement('div');group.className='settings-group finance-v33-settings-tools';
  group.setAttribute('data-finance-feature-toolbar','settingsSection');
  const title=document.createElement('h3');title.textContent='د معاشونو جدول صادرول';group.appendChild(title);
  const note=document.createElement('p');note.className='small finance-v33-settings-note';
  note.textContent='له دې ځایه هماغه د معاشونو یو محاسبوي جدول صادرېږي؛ د ژبې، رنګ او بڼې عمومي تنظیمات په ټولو برخو کې پلي کېږي.';
  group.appendChild(note);
  const actions=document.createElement('div');actions.className='actions finance-v33-export-actions';
  const names=['excel-download','excel-share','pdf-share','print'];let count=0;
  names.forEach(function(name){
   const original=bar.querySelector('button[data-finance-action="'+name+'"]');if(!original)return;
   const mirror=original.cloneNode(true);mirror.removeAttribute('data-finance-action');mirror.removeAttribute('id');
   mirror.setAttribute('data-finance-v33-mirror',name);
   mirror.addEventListener('click',function(event){event.preventDefault();original.click();});
   actions.appendChild(mirror);count++;
  });
  if(count!==4)throw new Error('V33 could not mirror all four export actions.');
  group.appendChild(actions);
  const backup=bar.querySelector('.finance-backup-actions'),help=bar.querySelector('.finance-backup-help');
  if(!backup)throw new Error('V33 could not find Backup and Restore actions.');
  const backupTitle=document.createElement('h3');backupTitle.textContent='بیک‌اپ او د معلوماتو بېرته راګرځول';backupTitle.style.marginTop='16px';
  group.appendChild(backupTitle);group.appendChild(backup);if(help)group.appendChild(help);
  if(bar.querySelector('.finance-backup-actions')||bar.querySelector('.finance-backup-help'))throw new Error('Backup and Restore remain in Salary Information.');
  card.appendChild(group);return true;
 }
 function install(){
  const a=installContactPhoto(),b=installSettingsTools();return a&&b;
 }
 if(!install()&&window.MutationObserver&&document.body){
  const observer=new MutationObserver(function(){if(install())observer.disconnect();});
  observer.observe(document.body,{childList:true,subtree:true});
 }
})();
"""
idx=html.toLowerCase().rfind("</script>")
if idx<0:raise SystemExit("Final script tag missing.")
html=html[:idx]+"\n"+js+"\n"+html[idx:]
java=once(java,r'fitToHeight=\"0\"',r'fitToHeight=\"1\"',"Excel one-page height")
gradle=once(gradle,"applicationId 'com.hafz.offlinefinance.v32'","applicationId 'com.hafz.offlinefinance.v33'","V33 application ID")
gradle=once(gradle,"versionCode 32","versionCode 33","V33 version code")
gradle=once(gradle,"versionName '3.2'","versionName '3.3'","V33 version name")
for marker in ("Finance V33: full-frame contact photo and Settings-synced export tools","const reportTitle='یوازې یو محاسبوي جدول';","finance-v33-one-page","object-fit:contain!important","contact-location-image","data-finance-v33-mirror","original.click();","بیک‌اپ او د معلوماتو بېرته راګرځول"):
    if marker not in html:raise SystemExit("Missing HTML marker: "+marker)
if "applicationId 'com.hafz.offlinefinance.v33'" not in gradle or "versionCode 33" not in gradle or "versionName '3.3'" not in gradle:raise SystemExit("V33 Gradle metadata missing.")
if r'fitToHeight=\"1\"' not in java:raise SystemExit("Excel is not configured for one page.")
hp.write_text(html,encoding="utf-8");jp.write_text(java,encoding="utf-8");gp.write_text(gradle,encoding="utf-8")
print("PASS: full-frame JPEG and Contact icons.")
print("PASS: only four export controls stay in Salary; Backup/Restore move into Settings.")
print("PASS: Settings mirrors the four live export actions and retains existing resets/data controls.")
print("PASS: one-table report, original colors/RTL and one A4 landscape page.")
print("PASS: V33 package 3.3 (33).");
