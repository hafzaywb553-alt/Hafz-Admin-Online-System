from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
hp=root/"app/src/main/assets/index.html"
gp=root/"app/build.gradle"
jp=root/"app/src/main/java/com/hafz/offlinefinance/MainActivity.java"
ap=root/"app/src/main/assets/profile-extra.jpg"
html=hp.read_text(encoding="utf-8")
gradle=gp.read_text(encoding="utf-8")
java=jp.read_text(encoding="utf-8")
def once(s,a,b,label):
    n=s.count(a)
    if n!=1: raise SystemExit(f"{label}: expected 1 anchor, found {n}")
    return s.replace(a,b,1)
if "Finance V31: second independent profile photo with Save As" in html:
    raise SystemExit("V31 is already applied.")

# Replace the legacy print return safely while retaining its A4/RTL rendering behavior.
# Replace the old HTML return with a safe array join. The original inline newline
# inside a single-quoted JavaScript string breaks parsing in some WebView/Node checks.
old_print_start = "function financePrintHTML(sectionId){"
old_print_end = "\nfunction runFinanceFeature(action,button){"
print_start = html.find(old_print_start)
print_end = html.find(old_print_end, print_start)
if print_start < 0 or print_end <= print_start:
    raise SystemExit("Could not locate the existing V30 A4 HTML print function.")
safe_print = r'''function financePrintHTML(sectionId){
 const section=$(sectionId);
 if(!section||!financeNodeVisible(section,document.body))throw new Error('The selected app section is not visible.');
 const clone=section.cloneNode(true);
 const sourceNodes=[section,...Array.from(section.querySelectorAll('*'))];
 const cloneNodes=[clone,...Array.from(clone.querySelectorAll('*'))];
 for(let i=sourceNodes.length-1;i>=1;i--){
  if(!financeNodeVisible(sourceNodes[i],section)&&cloneNodes[i]&&cloneNodes[i].parentNode)cloneNodes[i].remove();
 }
 clone.querySelectorAll('.finance-feature-toolbar').forEach(node=>node.remove());
 const sourceFields=Array.from(section.querySelectorAll('input,select,textarea')).filter(field=>financeNodeVisible(field,section));
 const printFields=Array.from(clone.querySelectorAll('input,select,textarea'));
 const styleProperties=['display','box-sizing','width','min-height','height','padding','border','border-radius','background-color','color','font-family','font-size','font-weight','line-height','text-align','box-shadow','margin'];
 printFields.forEach((field,index)=>{
  const source=sourceFields[index]||field;
  const value=document.createElement('div');
  value.textContent=financeFieldValue(source);
  value.className=(field.className||'')+' finance-print-value';
  const computed=window.getComputedStyle(source);
  styleProperties.forEach(property=>{
   const valueForProperty=computed.getPropertyValue(property);
   if(valueForProperty)value.style.setProperty(property,valueForProperty);
  });
  field.replaceWith(value);
 });
 const css=Array.from(document.querySelectorAll('style')).map(style=>style.textContent).join('\n');
 const pageCss='@page{size:A4 portrait;margin:12mm}html,body{width:720px!important;max-width:100%!important;margin:0 auto!important;padding:0!important;direction:rtl!important;text-align:right!important;-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important}body{background:var(--bg)!important;color:var(--text)!important;font-family:Tahoma,Arial,sans-serif!important}.main{width:100%!important;max-width:100%!important;padding:9px!important;margin:0 auto!important}.grid,.contact-grid{grid-template-columns:minmax(0,1fr)!important}.kpis{grid-template-columns:minmax(0,1fr)!important}.card{box-shadow:none!important;break-inside:auto!important}*{text-align:right!important}input,select,textarea,.finance-print-value{direction:rtl!important;text-align:right!important}.finance-print-value{display:block!important;white-space:pre-wrap;min-width:0}';
 const bodyClass=String(document.body.className||'').replace(/[^A-Za-z0-9 _-]/g,'');
 return [
  '<!doctype html><html lang="',
  (settings.lang||'ps'),
  '" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=720,initial-scale=1"><title>',
  financeSectionTitle(sectionId),
  '</title><style>',
  css,
  '\n',
  pageCss,
  '</style></head><body class="',
  bodyClass,
  '"><main class="main">',
  clone.outerHTML,
  '</main></body></html>'
 ].join('');
}'''
html = html[:print_start] + safe_print + html[print_end:]
if not ap.is_file() or ap.stat().st_size<5000 or not ap.read_bytes().startswith(bytes.fromhex("FFD8FF")):
    raise SystemExit("The second profile JPEG asset is missing or invalid.")

# This CSS is exclusively for the second photo. No .finance-profile-card rules are edited.
css=r"""
/* Finance V31: second independent portrait card, neon orbit and sparkles. */
.finance-extra-profile-card{
 display:flex;flex-direction:column;align-items:center;justify-content:center;gap:13px;
 width:100%;margin:24px auto 10px;padding:18px 12px 20px;text-align:center;box-sizing:border-box;
 border:1px solid rgba(113,180,222,.28);border-radius:22px;
 background:linear-gradient(145deg,rgba(18,52,83,.48),rgba(25,28,63,.58),rgba(58,37,82,.34));overflow:hidden;
}
.finance-extra-profile-title{margin:0;color:#f5e7b0;font-weight:900;font-size:1rem;text-shadow:0 0 9px rgba(255,214,125,.27)}
.finance-extra-photo-stage{
 position:relative;isolation:isolate;width:min(258px,78vw);padding:7px;border-radius:28px;
 background:linear-gradient(135deg,#4dd9e8,#9a7bff,#f2c66d,#f28abf,#4dd9e8);background-size:260% 260%;
 box-shadow:0 0 13px rgba(76,218,235,.24),0 0 25px rgba(164,112,255,.2);
 animation:financeV31FrameColor 16s ease-in-out infinite,financeV31FrameFloat 7s ease-in-out infinite;
}
.finance-extra-photo-stage::before{
 content:"";position:absolute;z-index:-1;inset:-10px;border-radius:36px;border:2px solid rgba(94,220,237,.72);
 box-shadow:0 0 9px rgba(94,220,237,.72),0 0 17px rgba(167,121,255,.48),0 0 25px rgba(244,197,109,.23);
 animation:financeV31FrameOrbit 22s linear infinite;pointer-events:none;
}
.finance-extra-photo-stage::after{
 content:"";position:absolute;inset:-4px;border-radius:32px;pointer-events:none;
 background:
 radial-gradient(circle,#fff2bd 0 2px,transparent 3px) 2% 12%/9px 9px no-repeat,
 radial-gradient(circle,#8cecff 0 2px,transparent 3px) 98% 23%/9px 9px no-repeat,
 radial-gradient(circle,#ffd86f 0 2px,transparent 3px) 96% 82%/9px 9px no-repeat,
 radial-gradient(circle,#e6b5ff 0 2px,transparent 3px) 4% 88%/9px 9px no-repeat,
 radial-gradient(circle,#fff2bd 0 1.7px,transparent 3px) 50% 0%/8px 8px no-repeat,
 radial-gradient(circle,#8cecff 0 1.7px,transparent 3px) 50% 100%/8px 8px no-repeat;
 filter:drop-shadow(0 0 5px rgba(255,222,135,.85));animation:financeV31SparkleOrbit 28s linear infinite;
}
.finance-extra-photo-stage img{
 position:relative;z-index:1;display:block;width:100%;height:auto;aspect-ratio:300/281;object-fit:cover;
 border-radius:22px;border:1px solid rgba(255,255,255,.72);box-shadow:inset 0 0 12px rgba(0,0,0,.18),0 3px 12px rgba(0,0,0,.24);
}
.finance-extra-photo-note{margin:0;color:var(--muted);font-size:.84rem;line-height:1.65}
.finance-extra-photo-download{
 min-width:184px;border:1px solid rgba(255,226,161,.42);background:linear-gradient(100deg,#315c89,#6951a0,#8b6336);
 color:#fff;font-weight:900;border-radius:13px;box-shadow:0 0 12px rgba(113,182,235,.24);
}
.finance-extra-photo-download:active{transform:scale(.98)}
@keyframes financeV31FrameColor{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
@keyframes financeV31FrameFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
@keyframes financeV31FrameOrbit{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes financeV31SparkleOrbit{from{transform:rotate(0deg)}to{transform:rotate(-360deg)}}
@media(prefers-reduced-motion:reduce){.finance-extra-photo-stage,.finance-extra-photo-stage::before,.finance-extra-photo-stage::after{animation:none!important}}
"""
i=html.rfind("</style>")
if i<0: raise SystemExit("No stylesheet anchor.")
html=html[:i]+css+"\n"+html[i:]

js=r"""
// Finance V31: second independent profile photo with Save As.
(function installSecondProfilePhoto(){
 const settingsSection=document.getElementById('settingsSection');
 if(!settingsSection) throw new Error('Settings section is missing.');
 if(settingsSection.querySelector('.finance-extra-profile-card')) return;
 const card=document.createElement('section');card.className='finance-extra-profile-card';
 const title=document.createElement('h3');title.className='finance-extra-profile-title';title.textContent='زما دویم انځور';
 const stage=document.createElement('div');stage.className='finance-extra-photo-stage';
 const photo=document.createElement('img');photo.src='profile-extra.jpg';photo.alt='دویم شخصي انځور';photo.loading='eager';stage.appendChild(photo);
 const note=document.createElement('p');note.className='finance-extra-photo-note';
 note.textContent='دا جلا دویم انځور دی؛ لومړنی انځور، چوکاټ او رڼاوې یې نه دي بدل شوي.';
 const download=document.createElement('button');download.type='button';download.className='btn finance-extra-photo-download';
 download.innerHTML='<span aria-hidden="true">⬇</span><span>عکس ډاونلوډ</span>';
 download.addEventListener('click',function(){
  if(window.NativeApp&&NativeApp.downloadExtraProfilePhoto){NativeApp.downloadExtraProfilePhoto();return;}
  const link=document.createElement('a');link.href='profile-extra.jpg';link.download='Hafiz-Profile-Photo-2.jpg';
  document.body.appendChild(link);link.click();link.remove();
 });
 card.appendChild(title);card.appendChild(stage);card.appendChild(note);card.appendChild(download);
 settingsSection.appendChild(card);
})();
"""
i=html.lower().rfind("</script>")
if i<0: raise SystemExit("No application script closing tag.")
html=html[:i]+js+"\n"+html[i:]

java=once(java,"import java.io.IOException;","import java.io.IOException;\nimport java.io.InputStream;\nimport java.io.OutputStream;","V31 IO imports")
java=once(java,"    private static final int DEVICE_CREDENTIAL_REQUEST = 4183;","    private static final int DEVICE_CREDENTIAL_REQUEST = 4183;\n    private static final int EXTRA_PROFILE_PHOTO_SAVE_REQUEST = 4184;","V31 request code")
save=r'''    /** Saves the second supplied profile photo through Android's system Save As picker. */
    private void requestExtraProfilePhotoSave() {
        try {
            Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
            intent.addCategory(Intent.CATEGORY_OPENABLE);
            intent.setType("image/jpeg");
            intent.putExtra(Intent.EXTRA_TITLE, "Hafiz-Profile-Photo-2.jpg");
            startActivityForResult(intent, EXTRA_PROFILE_PHOTO_SAVE_REQUEST);
        } catch (Exception error) {
            toast("د عکس د خوندي کولو کړکۍ پرانیستل نه شوه: " + error.getMessage());
        }
    }

    private void writeExtraProfilePhoto(Uri destination) {
        try (InputStream input = getAssets().open("profile-extra.jpg");
             OutputStream output = getContentResolver().openOutputStream(destination, "w")) {
            if (output == null) throw new IOException("د فایل د لیکلو لاره پرانیستل نه شوه.");
            byte[] buffer = new byte[8192];
            int count;
            while ((count = input.read(buffer)) != -1) output.write(buffer, 0, count);
            output.flush();
            toast("دویم انځور په بریالیتوب خوندي شو.");
        } catch (Exception error) {
            toast("د عکس خوندي کول ناکام شول: " + error.getMessage());
        }
    }

'''
java=once(java,"    private void shareTextNative(String text) {",save+"    private void shareTextNative(String text) {","V31 save methods")
activity_method = "protected void onActivityResult("
if java.count(activity_method) != 1:
    raise SystemExit("V31 activity result: expected exactly one method.")
method_start = java.find(activity_method)
method_body = java.find("{", method_start)
if method_body < 0:
    raise SystemExit("V31 activity result: opening brace not found.")
activity_branch = """
        if (requestCode == EXTRA_PROFILE_PHOTO_SAVE_REQUEST) {
            if (resultCode == RESULT_OK && data != null && data.getData() != null) {
                writeExtraProfilePhoto(data.getData());
            }
            return;
        }
"""
java = java[:method_body + 1] + activity_branch + java[method_body + 1:]

anchor="        @JavascriptInterface\n        public void shareCurrentApk() {"
java=once(java,anchor,
"        @JavascriptInterface\n        public void downloadExtraProfilePhoto() {\n            runOnUiThread(() -> MainActivity.this.requestExtraProfilePhotoSave());\n        }\n\n"+anchor,
"V31 Javascript bridge")
gradle=once(gradle,"applicationId 'com.hafz.offlinefinance.v30'","applicationId 'com.hafz.offlinefinance.v31'","V31 app id")
gradle=once(gradle,"versionCode 30","versionCode 31","V31 code")
gradle=once(gradle,"versionName '3.0'","versionName '3.1'","V31 name")

for x in ("Finance V31: second independent profile photo with Save As","finance-extra-profile-card","profile-extra.jpg","financeV31SparkleOrbit","عکس ډاونلوډ"):
    if x not in html: raise SystemExit("Missing V31 UI marker: "+x)
for x in ("Finance V30: clean bank page and animated profile orbit","financeV30HaloRotate","financeV30GoldOrbit","profile.className='finance-profile-card'"):
    if x not in html: raise SystemExit("Original first photo design was not preserved: "+x)
for x in ("EXTRA_PROFILE_PHOTO_SAVE_REQUEST","Intent.ACTION_CREATE_DOCUMENT",'getAssets().open("profile-extra.jpg")',"downloadExtraProfilePhoto()"):
    if x not in java: raise SystemExit("Missing native download marker: "+x)
if "applicationId 'com.hafz.offlinefinance.v31'" not in gradle or "versionCode 31" not in gradle or "versionName '3.1'" not in gradle:
    raise SystemExit("V31 package/version metadata is incomplete.")
hp.write_text(html,encoding="utf-8");jp.write_text(java,encoding="utf-8");gp.write_text(gradle,encoding="utf-8")
print("PASS: first profile image, its V30 style, lights and motion remain unchanged.")
print("PASS: second image is appended as a separate card at the end of Settings.")
print("PASS: independent slow neon frame and sparkle rotation added.")
print("PASS: Android Save As download added without broad storage permission.")
print("PASS: V31 package/version metadata.")
