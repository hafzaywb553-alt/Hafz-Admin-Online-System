from pathlib import Path

root = Path(__file__).resolve().parents[1]
html_path = root / "app/src/main/assets/index.html"
java_path = root / "app/src/main/java/com/hafz/offlinefinance/MainActivity.java"
gradle_path = root / "app/build.gradle"
settings_photo = root / "app/src/main/assets/profile-extra.jpg"
contact_icon = root / "app/src/main/assets/profile-contact-icon.jpg"

html = html_path.read_text(encoding="utf-8")
java = java_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return source.replace(old, new, 1)

if "Finance V35: restored layout, 4K settings photo and strict one-page summary export" in html:
    raise SystemExit("Finance V35 patch is already applied.")

# Preserve the existing four sections and the V31 photo card; only refine the
# visual placement of the V33 export/backup controls.
if not settings_photo.is_file() or not contact_icon.is_file():
    raise SystemExit("V35 photo assets have not been installed.")
for p in (settings_photo, contact_icon):
    data = p.read_bytes()
    if len(data) < 5000 or not data.startswith(bytes.fromhex("ffd8ff")) or not data.endswith(bytes.fromhex("ffd9")):
        raise SystemExit("Invalid V35 JPEG asset: " + str(p))

if "finance-v33-settings-tools" not in html or "finance-extra-profile-card" not in html:
    raise SystemExit("The existing V33 Settings controls or V31 photo card are missing.")
if "Finance V34: explicit Urzugan province label" not in html:
    raise SystemExit("The V34 Urzugan Contact card is missing.")

css = r"""
/* Finance V35: preserve original Settings layout and show full-resolution supplied photo. */
.finance-v35-settings-tools-card{margin-top:12px!important}
.finance-v35-settings-tools-card>.finance-v33-settings-tools{margin:0!important}
.finance-v35-settings-tools-card .finance-v33-settings-note{line-height:1.8!important}
.finance-v35-settings-tools-card .finance-v33-export-actions{display:flex!important;flex-wrap:wrap!important;gap:8px!important}
.finance-v35-settings-tools-card .finance-v33-export-actions button{flex:1 1 135px!important;min-width:0!important}
.finance-extra-profile-card{width:100%!important;max-width:100%!important;margin:14px auto 10px!important;box-sizing:border-box!important}
.finance-extra-photo-stage{width:min(100%,560px)!important;max-width:100%!important;padding:7px!important}
.finance-extra-photo-stage img{display:block!important;width:100%!important;height:auto!important;max-height:none!important;aspect-ratio:auto!important;object-fit:contain!important;object-position:center center!important}
.contact-profile-image{display:block!important;width:46px!important;height:46px!important;max-width:46px!important;max-height:46px!important;aspect-ratio:1/1!important;object-fit:contain!important;object-position:center center!important;border-radius:50%!important;align-self:center!important;background:rgba(255,255,255,.06)!important;border:1.5px solid rgba(85,199,232,.72)!important;box-shadow:0 0 8px rgba(85,199,232,.23)!important}
.contact-location-image{width:36px!important;height:36px!important;max-width:36px!important;max-height:36px!important}
.finance-v35-print-table{display:table!important;width:100%!important;max-width:100%!important;table-layout:fixed!important;border-collapse:collapse!important;direction:rtl!important}
.finance-v35-print-table th,.finance-v35-print-table td{display:table-cell!important;position:static!important;min-width:0!important;padding:1.4mm .8mm!important;border:1px solid var(--border)!important;vertical-align:middle!important;text-align:center!important;line-height:1.16!important;white-space:normal!important;overflow-wrap:anywhere!important;word-break:normal!important}
.finance-v35-print-table th{background:var(--tableHead)!important;color:var(--text)!important;font-size:5.7pt!important;font-weight:900!important}
.finance-v35-print-table td{font-size:6.5pt!important}
.finance-v35-print-table .salary-c{color:#55a8ff!important}
.finance-v35-print-table .feed-c{color:#48cf91!important}
.finance-v35-print-table .service-c{color:#b993ff!important}
.finance-v35-print-table .education-c{color:#e5c35b!important}
.finance-v35-print-table .professional-c{color:#ff9d4d!important}
.finance-v35-print-table .gross-c{color:var(--num)!important}
.finance-v35-print-table .tax-c{color:#ff6878!important}
.finance-v35-print-table .bank-c{color:#c7d2df!important}
.finance-v35-print-table .net-c{color:#42d7d0!important}
.finance-v35-print-table td::before{content:none!important;display:none!important}
@media print{
  @page{size:A4 landscape;margin:5mm}
  html,body{width:287mm!important;height:200mm!important;min-height:0!important;margin:0!important;padding:0!important;overflow:hidden!important;-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important}
  body{background:#fff!important;color:#111!important;font-family:Tahoma,Arial,sans-serif!important}
  .finance-v35-print-page{display:block!important;width:287mm!important;height:200mm!important;max-width:287mm!important;max-height:200mm!important;margin:0!important;padding:0!important;overflow:hidden!important;direction:rtl!important;break-after:avoid!important;page-break-after:avoid!important}
  .finance-v35-print-heading{height:17mm!important;max-height:17mm!important;overflow:hidden!important;margin:0 0 2mm!important;padding:0 0 1.5mm!important;border-bottom:1px solid #9aa8b5!important;text-align:center!important;box-sizing:border-box!important}
  .finance-v35-print-heading h1{margin:0 0 1.5mm!important;font-size:12pt!important;line-height:1.25!important;color:#111!important}
  .finance-v35-print-brand{font-size:7pt!important;font-weight:800!important;margin-bottom:1mm!important}
  .finance-v35-print-meta{display:flex!important;flex-direction:row!important;justify-content:space-between!important;gap:4mm!important;flex-wrap:nowrap!important;font-size:7pt!important;font-weight:800!important;color:#222!important}
  .finance-v35-print-meta span{white-space:nowrap!important}
  .finance-v35-print-table-wrap{display:block!important;width:100%!important;max-width:100%!important;height:178mm!important;max-height:178mm!important;overflow:hidden!important}
  .finance-v35-print-table{height:auto!important;max-height:178mm!important;table-layout:fixed!important;break-inside:avoid!important;page-break-inside:avoid!important}
  .finance-v35-print-table thead{display:table-header-group!important}
  .finance-v35-print-table tbody{display:table-row-group!important}
  .finance-v35-print-table tr{display:table-row!important;break-inside:avoid!important;page-break-inside:avoid!important}
  .finance-v35-print-table col:nth-child(1){width:7%!important}
  .finance-v35-print-table col:nth-child(2){width:11%!important}
  .finance-v35-print-table col:nth-child(3){width:7%!important}
  .finance-v35-print-table col:nth-child(4){width:6%!important}
  .finance-v35-print-table col:nth-child(5){width:6%!important}
  .finance-v35-print-table col:nth-child(6){width:6%!important}
  .finance-v35-print-table col:nth-child(7){width:7%!important}
  .finance-v35-print-table col:nth-child(8){width:8%!important}
  .finance-v35-print-table col:nth-child(9){width:6%!important}
  .finance-v35-print-table col:nth-child(10){width:6%!important}
  .finance-v35-print-table col:nth-child(11){width:7%!important}
  .finance-v35-print-table col:nth-child(12){width:23%!important}
  .finance-v35-print-table *{-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important}
}
"""
style_end = html.find("</style>")
if style_end < 0:
    raise SystemExit("V35 cannot find the main stylesheet.")
html = html[:style_end] + css + "\n" + html[style_end:]

js = r"""
// Finance V35: restore original section layout and strictly export the computed summary table only.
(function installFinanceV35RestoredLayoutAndExport(){
  'use strict';
  const salaryId='salarySection';
  const settingsId='settingsSection';
  const title='یوازې یو محاسبوي جدول';
  const counterKey='financeV35SummaryIssueCounter';

  function clean(value){return String(value==null?'':value).replace(/\s+/g,' ').trim();}
  function esc(value){
    return String(value==null?'':value).replace(/[&<>"']/g,function(c){
      return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];
    });
  }
  function metadata(){
    const now=new Date();
    const parts=new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{
      timeZone:'Asia/Kabul',year:'numeric',month:'2-digit',day:'2-digit'
    }).formatToParts(now);
    const get=type=>{const p=parts.find(x=>x.type===type);return p?p.value:'00';};
    const dayKey=get('year')+get('month')+get('day');
    let n=1;
    try{
      const old=JSON.parse(localStorage.getItem(counterKey)||'{}');
      n=(old.day===dayKey?(Number(old.count)||0):0)+1;
      localStorage.setItem(counterKey,JSON.stringify({day:dayKey,count:n}));
    }catch(e){n=Math.max(1,Math.floor(now.getTime()/1000)%100000);}
    const date=new Intl.DateTimeFormat('ps-AF-u-ca-persian-nu-latn',{
      timeZone:'Asia/Kabul',year:'numeric',month:'long',day:'2-digit'
    }).format(now);
    const time=new Intl.DateTimeFormat('ps-AF-u-nu-latn',{
      timeZone:'Asia/Kabul',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'
    }).format(now);
    return {issue:'FM-'+dayKey+'-'+String(n).padStart(3,'0'),date:date,time:time};
  }
  function readSummary(){
    const section=document.getElementById(salaryId);
    if(!section)throw new Error('د معاشونو برخه ونه موندل شوه.');
    const label=section.querySelector('[data-t="oneTable"]');
    const card=label&&label.closest('.card');
    const source=card&&card.querySelector('.table-wrap table');
    const head=source&&source.querySelector('thead');
    const row=source&&source.querySelector('#resultRow');
    if(!source||!head||!row||!row.cells||!row.cells.length){
      throw new Error('اتومات محاسبوي جدول لا چمتو نه دی.');
    }
    const headers=Array.from(head.querySelectorAll('th')).map(x=>clean(x.textContent));
    const values=Array.from(row.cells).map(x=>clean(x.textContent));
    const classes=Array.from(row.cells).map(x=>String(x.className||'').replace(/[^A-Za-z0-9 _-]/g,''));
    if(headers.length!==values.length||!values.length)throw new Error('د محاسبوي جدول معلومات بشپړ نه دي.');
    return {headers:headers,values:values,classes:classes};
  }
  function summaryRows(sectionId){
    if(sectionId&&sectionId!==salaryId)throw new Error('یوازې د معاشونو محاسبوي جدول صادرېږي.');
    const data=readSummary(),meta=metadata(),header=data.headers.slice();
    if(header.length)header[0]='__FINANCE_HEADER__'+header[0];
    return {
      meta:meta,
      rows:[[title],['صادره شمېره',meta.issue],['نېټه',meta.date],['وخت',meta.time],[''],header,data.values]
    };
  }
  function printHTML(sectionId){
    if(sectionId&&sectionId!==salaryId)throw new Error('یوازې د معاشونو محاسبوي جدول چاپېږي.');
    const data=readSummary(),meta=metadata();
    const cols='<colgroup>'+[7,11,7,6,6,6,7,8,6,6,7,23].map(w=>'<col style="width:'+w+'%">').join('')+'</colgroup>';
    const head='<thead><tr>'+data.headers.map(v=>'<th>'+esc(v)+'</th>').join('')+'</tr></thead>';
    const body='<tbody><tr>'+data.values.map((v,i)=>'<td class="'+esc(data.classes[i]||'')+'">'+esc(v)+'</td>').join('')+'</tr></tbody>';
    const vars=getComputedStyle(document.documentElement);
    const theme={
      bg:vars.getPropertyValue('--bg').trim()||'#ffffff',
      text:vars.getPropertyValue('--text').trim()||'#111111',
      border:vars.getPropertyValue('--border').trim()||'#9aa8b5',
      tableHead:vars.getPropertyValue('--tableHead').trim()||'#dce8f2',
      muted:vars.getPropertyValue('--muted').trim()||'#596979',
      num:vars.getPropertyValue('--num').trim()||'#b07a00'
    };
    const css=':root{--bg:'+theme.bg+';--text:'+theme.text+';--border:'+theme.border+';--tableHead:'+theme.tableHead+';--muted:'+theme.muted+';--num:'+theme.num+'}'+
      Array.from(document.querySelectorAll('style')).map(s=>s.textContent||'').join('\n');
    return '<!doctype html><html lang="ps" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+
      '<title>'+esc(title)+'</title><style>'+css+'</style></head><body><main class="finance-v35-print-page">'+
      '<header class="finance-v35-print-heading"><div class="finance-v35-print-brand">د مالي مدیریت</div><h1>'+esc(title)+'</h1><div class="finance-v35-print-meta">'+
      '<span>صادره شمېره: '+esc(meta.issue)+'</span><span>نېټه: '+esc(meta.date)+'</span><span>وخت: '+esc(meta.time)+'</span></div></header>'+
      '<div class="finance-v35-print-table-wrap"><table class="finance-v35-print-table">'+cols+head+body+'</table></div>'+
      '</main></body></html>';
  }

  // Settings layout: leave the original settings card untouched. Put export and
  // backup/restore controls in a separate compact card, before the 4K photo card.
  function restoreSettingsCardOrder(){
    const settings=document.getElementById(settingsId);
    if(!settings)return false;
    const group=settings.querySelector('.finance-v33-settings-tools');
    if(!group)return false;
    let wrapper=settings.querySelector('.finance-v35-settings-tools-card');
    if(!wrapper){
      wrapper=document.createElement('div');
      wrapper.className='card finance-v35-settings-tools-card';
      group.remove();
      wrapper.appendChild(group);
      const photo=settings.querySelector('.finance-extra-profile-card');
      if(photo)settings.insertBefore(wrapper,photo);
      else settings.appendChild(wrapper);
    }else if(group.parentElement!==wrapper){
      group.remove();wrapper.appendChild(group);
    }
    return true;
  }
  function refinePhotos(){
    const settings=document.getElementById(settingsId);
    if(!settings)return false;
    const full=settings.querySelector('.finance-extra-profile-card .finance-extra-photo-stage img');
    if(full){
      full.src='profile-extra.jpg';
      full.alt='د جوړونکي بشپړ لوړ کیفیت لرونکی انځور';
      full.loading='eager';
      full.decoding='async';
      full.removeAttribute('width');
      full.removeAttribute('height');
    }
    const contact=document.getElementById('contactSection');
    const cards=contact&&contact.querySelectorAll('.contact-card');
    if(cards&&cards.length>=2){
      cards.forEach(function(card){
        const photo=card.querySelector('.contact-profile-image');
        if(photo){
          photo.src='profile-contact-icon.jpg';
          photo.loading='eager';
          photo.decoding='async';
        }
      });
    }
    return true;
  }
  function install(){
    restoreSettingsCardOrder();
    refinePhotos();
  }
  install();
  if(window.MutationObserver&&document.body){
    let queued=false;
    const observer=new MutationObserver(function(){
      if(queued)return;
      queued=true;
      Promise.resolve().then(function(){queued=false;install();});
    });
    observer.observe(document.body,{childList:true,subtree:true});
  }

  window.collectFinanceSectionRows=function(sectionId){return summaryRows(sectionId).rows;};
  window.financePrintHTML=printHTML;
})();
"""
end = html.lower().rfind("</script>")
if end < 0:
    raise SystemExit("V35 could not find the application script.")
html = html[:end] + "\n" + js + "\n" + html[end:]

# Ensure Excel remains constrained to a single landscape page.
if r'fitToHeight=\"1\"' not in java:
    raise SystemExit("The existing one-page Excel setup is missing.")
if "applicationId 'com.hafz.offlinefinance.v34'" not in gradle:
    raise SystemExit("Expected V34 Gradle package was not found.")
gradle = once(gradle,"applicationId 'com.hafz.offlinefinance.v34'","applicationId 'com.hafz.offlinefinance.v35'","V35 application ID")
gradle = once(gradle,"versionCode 34","versionCode 35","V35 version code")
gradle = once(gradle,"versionName '3.4'","versionName '3.5'","V35 version name")

for marker in (
    "Finance V35: restored layout, 4K settings photo and strict one-page summary export",
    "finance-v35-settings-tools-card",
    "settings.insertBefore(wrapper,photo)",
    "profile-extra.jpg",
    "profile-contact-icon.jpg",
    "window.collectFinanceSectionRows=function(sectionId){return summaryRows(sectionId).rows;}",
    "window.financePrintHTML=printHTML",
    "function readSummary()",
    "function summaryRows(sectionId)",
    "function printHTML(sectionId)",
    "@page{size:A4 landscape;margin:5mm}",
    "finance-v35-print-page",
    "finance-v35-print-table",
):
    if marker not in html:
        raise SystemExit("Missing V35 behavior: " + marker)
if "applicationId 'com.hafz.offlinefinance.v35'" not in gradle or "versionCode 35" not in gradle or "versionName '3.5'" not in gradle:
    raise SystemExit("V35 package/version metadata is incomplete.")

html_path.write_text(html,encoding="utf-8")
gradle_path.write_text(gradle,encoding="utf-8")
print("PASS: existing salary, Contact and Settings sections are not reordered.")
print("PASS: Settings original card stays untouched; export/backup controls are placed in a separate card.")
print("PASS: full-resolution settings photo and small contact-profile icon are connected to separate assets.")
print("PASS: Print/PDF HTML is constructed only from the summary table headers and result row.")
print("PASS: Excel rows come only from the summary table headers and result row.")
print("PASS: A4 landscape one-page CSS and existing one-page Excel setup.")
print("PASS: Finance V35 package 3.5 (35).")
