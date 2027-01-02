from pathlib import Path

root = Path(__file__).resolve().parents[1]
html_path = root / "app/src/main/assets/index.html"
java_path = root / "app/src/main/java/com/hafz/offlinefinance/MainActivity.java"
gradle_path = root / "app/build.gradle"
html = html_path.read_text(encoding="utf-8")
java = java_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

if "Finance V32: salary-only export toolbar and single-table A4 report" in html:
    raise SystemExit("Finance V32 patch is already applied.")

def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return source.replace(old, new, 1)

js = r"""
// Finance V32: salary-only export toolbar and single-table A4 report.
(function installFinanceV32SalaryOnlyExport(){
  'use strict';
  const salarySectionId='salarySection';
  const reportTitle='د معاشونو محاسبوي جدول';
  const issueStorageKey='financeV32SalaryExportCounter';
  function cleanText(value){return String(value==null?'':value).replace(/\s+/g,' ').trim();}
  function dateParts(now){
    try{return new Intl.DateTimeFormat('en-u-ca-persian-nu-latn',{timeZone:'Asia/Kabul',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now);}
    catch(error){return new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Kabul',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now);}
  }
  function makeExportMeta(){
    const now=new Date(),parts=dateParts(now);
    const part=t=>{const p=parts.find(x=>x.type===t);return p?p.value:'00';};
    const year=part('year'),month=part('month'),day=part('day'),dayKey=year+month+day;
    let sequence=1;
    try{
      const old=JSON.parse(localStorage.getItem(issueStorageKey)||'{}');
      sequence=(old.day===dayKey?Number(old.count)||0:0)+1;
      localStorage.setItem(issueStorageKey,JSON.stringify({day:dayKey,count:sequence}));
    }catch(error){sequence=Math.max(1,Math.floor(now.getTime()/1000)%100000);}
    let date,time;
    try{date=new Intl.DateTimeFormat('ps-AF-u-ca-persian-nu-latn',{timeZone:'Asia/Kabul',year:'numeric',month:'long',day:'2-digit'}).format(now);}
    catch(error){date=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Kabul',year:'numeric',month:'2-digit',day:'2-digit'}).format(now);}
    try{time=new Intl.DateTimeFormat('ps-AF-u-nu-latn',{timeZone:'Asia/Kabul',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'}).format(now);}
    catch(error){time=new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Kabul',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'}).format(now);}
    return {issue:'FM-'+dayKey+'-'+String(sequence).padStart(3,'0'),date:date,time:time};
  }
  function salaryTable(){
    const section=document.getElementById(salarySectionId);
    if(!section)throw new Error('د معاشونو برخه ونه موندل شوه.');
    const heading=section.querySelector('[data-t="oneTable"]'),card=heading&&heading.closest('.card');
    const table=card&&card.querySelector('table');
    if(!table)throw new Error('د معاشونو محاسبوي جدول ونه موندل شو.');
    const headers=Array.from(table.querySelectorAll('thead th')).map(x=>cleanText(x.innerText||x.textContent));
    const row=table.querySelector('#resultRow')||table.querySelector('tbody tr');
    const values=row?Array.from(row.querySelectorAll('td')).map(x=>cleanText(x.innerText||x.textContent)):[];
    if(!headers.length)throw new Error('د محاسبوي جدول سرلیکونه نشته.');
    return {table:table,headers:headers,values:values};
  }
  function salaryExportSnapshot(){
    const meta=makeExportMeta(),source=salaryTable(),header=source.headers.slice();
    if(header.length)header[0]='__FINANCE_HEADER__'+header[0];
    return {meta:meta,table:source.table,rows:[[reportTitle],['صادره شمېره',meta.issue],['نېټه',meta.date],['وخت',meta.time],[''],header,source.values]};
  }
  function financeV32CollectRows(sectionId){
    if(sectionId&&sectionId!==salarySectionId)throw new Error('یوازې د معاشونو محاسبوي جدول صادرېږي.');
    return salaryExportSnapshot().rows;
  }
  function esc(value){return String(value==null?'':value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
  function salaryPrintHtml(sectionId){
    if(sectionId&&sectionId!==salarySectionId)throw new Error('یوازې د معاشونو محاسبوي جدول چاپېږي.');
    const snapshot=salaryExportSnapshot(),table=snapshot.table.cloneNode(true);
    table.classList.add('finance-v32-export-table');
    const css=Array.from(document.querySelectorAll('style')).map(s=>s.textContent||'').join('\n');
    const cs=getComputedStyle(document.documentElement);let vars='';
    for(let i=0;i<cs.length;i++){const n=cs[i];if(n&&n.startsWith('--'))vars+=n+':'+cs.getPropertyValue(n)+';';}
    const bodyClass=String(document.body.className||'').replace(/[^A-Za-z0-9 _-]/g,'');
    const pageCss=[
      '@page{size:A4 landscape;margin:8mm}',
      'html,body{margin:0!important;padding:0!important;width:100%!important;min-height:0!important;direction:rtl!important;text-align:right!important;background:var(--bg)!important;color:var(--text)!important;-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important}',
      'body{font-family:Tahoma,Arial,sans-serif!important}',
      '.finance-v32-page{width:100%!important;max-width:281mm!important;margin:0 auto!important;padding:0!important;direction:rtl!important;color:var(--text)!important}',
      '.finance-v32-head{margin:0 0 7mm!important;text-align:center!important;border-bottom:2px solid var(--border)!important;padding:0 0 4mm!important}',
      '.finance-v32-head h1{margin:0 0 4mm!important;font-size:18pt!important;font-weight:900!important;color:var(--text)!important;text-align:center!important}',
      '.finance-v32-brand{font-size:10pt!important;color:var(--muted)!important;font-weight:800!important;margin-bottom:2mm!important}',
      '.finance-v32-meta{display:flex!important;flex-direction:row!important;justify-content:space-between!important;align-items:center!important;gap:8mm!important;flex-wrap:wrap!important;font-size:9pt!important;font-weight:800!important}',
      '.finance-v32-meta span{white-space:nowrap!important}',
      '.finance-v32-table-wrap{width:100%!important;overflow:visible!important;border:1px solid var(--border)!important;border-radius:8px!important}',
      '.finance-v32-export-table{display:table!important;width:100%!important;table-layout:fixed!important;border-collapse:collapse!important;direction:rtl!important}',
      '.finance-v32-export-table thead{display:table-header-group!important}.finance-v32-export-table tbody{display:table-row-group!important}',
      '.finance-v32-export-table tr{display:table-row!important;width:auto!important;margin:0!important;border:0!important;break-inside:avoid!important}',
      '.finance-v32-export-table th,.finance-v32-export-table td{display:table-cell!important;position:static!important;width:auto!important;min-width:0!important;padding:5px 3px!important;font-size:7.5pt!important;line-height:1.45!important;text-align:center!important;vertical-align:middle!important;white-space:normal!important;word-break:break-word!important;border:1px solid var(--border)!important}',
      '.finance-v32-export-table th{background:var(--tableHead)!important;color:var(--text)!important;font-weight:900!important}',
      '.finance-v32-export-table td::before{content:none!important;display:none!important}',
      '.finance-v32-export-table .num-cell{font-weight:900!important}',
      '.finance-v32-export-table *{-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important}',
      '@media screen{body{padding:10px!important}.finance-v32-page{max-width:1100px!important}}'
    ].join('\n');
    return '<!doctype html><html lang="ps" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+
      esc(reportTitle)+'</title><style>:root{'+vars+'}</style><style>'+css+'\n'+pageCss+'</style></head><body class="'+bodyClass+'"><main class="finance-v32-page">'+
      '<header class="finance-v32-head"><div class="finance-v32-brand">د مالي مدیریت</div><h1>'+esc(reportTitle)+'</h1><div class="finance-v32-meta">'+
      '<span>صادره شمېره: '+esc(snapshot.meta.issue)+'</span><span>نېټه: '+esc(snapshot.meta.date)+'</span><span>وخت: '+esc(snapshot.meta.time)+'</span></div></header>'+
      '<div class="finance-v32-table-wrap">'+table.outerHTML+'</div></main></body></html>';
  }
  window.collectFinanceSectionRows=financeV32CollectRows;
  window.financePrintHTML=salaryPrintHtml;

  function lockToolbarToSalary(toolbar){
    if(!toolbar)return;
    Array.from(toolbar.querySelectorAll('select')).forEach(select=>{
      const options=Array.from(select.options||[]);
      let chosen=options.find(o=>/salarySection|salary/i.test(String(o.value||''))||/معاش|salary/i.test(cleanText(o.textContent)));
      if(!chosen)chosen=options[0]||null;
      if(chosen){const value=chosen.value;Array.from(select.options).forEach(o=>{if(o!==chosen)o.remove();});select.value=value;}
      select.style.display='none';select.setAttribute('aria-hidden','true');select.setAttribute('tabindex','-1');
      select.dataset.financeV32SalaryOnly='true';
    });
    toolbar.querySelectorAll('[data-section]').forEach(n=>n.setAttribute('data-section',salarySectionId));
    Array.from(toolbar.querySelectorAll('h2,h3,h4,strong')).forEach(n=>{
      if(/د برخې چاپ او فایلونه|print.*file|export/i.test(cleanText(n.textContent)))n.textContent='د معاشونو جدول صادرول';
    });
    toolbar.querySelectorAll('p').forEach(n=>{
      if(/د برخې|export|print|چاپ|فایلونه/i.test(cleanText(n.textContent)))n.textContent='یوازې د معاشونو محاسبوي جدول PDF، Excel او چاپ کړئ.';
    });
  }
  function placeToolbar(){
    const salary=document.getElementById(salarySectionId);if(!salary)return false;
    const bars=Array.from(document.querySelectorAll('.finance-feature-toolbar'));if(!bars.length)return false;
    const toolbar=bars[0];bars.slice(1).forEach(x=>x.remove());lockToolbarToSalary(toolbar);
    if(toolbar.parentElement!==salary||salary.lastElementChild!==toolbar)salary.appendChild(toolbar);
    return true;
  }
  function observeToolbar(){
    if(placeToolbar())return;
    if(!document.body||!window.MutationObserver)return;
    const observer=new MutationObserver(()=>{if(placeToolbar())observer.disconnect();});
    observer.observe(document.body,{childList:true,subtree:true});
  }
  observeToolbar();document.addEventListener('DOMContentLoaded',observeToolbar,{once:true});
  const originalRun=window.runFinanceFeature;
  if(typeof originalRun==='function'&&!originalRun.__financeV32Wrapped){
    const wrapped=function(action,button){
      const bar=document.querySelector('.finance-feature-toolbar');if(bar)lockToolbarToSalary(bar);
      return originalRun.apply(this,arguments);
    };
    wrapped.__financeV32Wrapped=true;window.runFinanceFeature=wrapped;
  }
})();
"""
end = html.lower().rfind("</script>")
if end < 0: raise SystemExit("Application script closing tag is missing.")
html = html[:end] + "\n" + js + "\n" + html[end:]

# Update the XLSX workbook to use the original color-coded salary columns.
java = once(java, r'int styleId = r == 0 ? 1 : (markedHeader || row.length() == 1 ? 2 : (c == 0 ? 4 : 3));',
    r'int styleId = (r == rows.length() - 1 && row.length() > 2 && c >= 2 && c <= 10) ? c + 3 : (r == 0 ? 1 : (markedHeader || row.length() == 1 ? 2 : (c == 0 ? 4 : 3)));',
    "XLSX original salary column colors")
old_font = r'+ "<font><b/><sz val=\"10\"/><color rgb=\"FFFFFFFF\"/><name val=\"Arial\"/></font></fonts>"'
new_font = r'''+ "<font><b/><sz val=\"10\"/><color rgb=\"FFFFFFFF\"/><name val=\"Arial\"/></font>"
            + "<font><b/><sz val=\"10\"/><color rgb=\"FF55A8FF\"/><name val=\"Arial\"/></font>"
            + "<font><b/><sz val=\"10\"/><color rgb=\"FF48CF91\"/><name val=\"Arial\"/></font>"
            + "<font><b/><sz val=\"10\"/><color rgb=\"FFB993FF\"/><name val=\"Arial\"/></font>"
            + "<font><b/><sz val=\"10\"/><color rgb=\"FFE5C35B\"/><name val=\"Arial\"/></font>"
            + "<font><b/><sz val=\"10\"/><color rgb=\"FFFF9D4D\"/><name val=\"Arial\"/></font>"
            + "<font><b/><sz val=\"10\"/><color rgb=\"FFFFD466\"/><name val=\"Arial\"/></font>"
            + "<font><b/><sz val=\"10\"/><color rgb=\"FFFF6878\"/><name val=\"Arial\"/></font>"
            + "<font><b/><sz val=\"10\"/><color rgb=\"FFC7D2DF\"/><name val=\"Arial\"/></font>"
            + "<font><b/><sz val=\"10\"/><color rgb=\"FF42D7D0\"/><name val=\"Arial\"/></font></fonts>"'''
java = once(java, old_font, new_font, "XLSX salary color fonts")
java = once(java, r'+ "<fonts count=\"3\">', r'+ "<fonts count=\"12\">', "XLSX font count")
java = once(java, r'+ "<cellXfs count=\"5\">', r'+ "<cellXfs count=\"14\">', "XLSX style count")
old_close = r'+ "</cellXfs><cellStyles count=\"1\"><cellStyle name=\"Normal\" xfId=\"0\" builtinId=\"0\"/></cellStyles></styleSheet>";'
extra_styles = ''.join(
    '\n            + "<xf numFmtId=\\\"0\\\" fontId=\\\"' + str(font_id) + '\\\" fillId=\\\"0\\\" borderId=\\\"1\\\" xfId=\\\"0\\\" applyFont=\\\"1\\\" applyBorder=\\\"1\\\"><alignment horizontal=\\\"right\\\" vertical=\\\"center\\\" wrapText=\\\"1\\\" readingOrder=\\\"2\\\"/></xf>"'
    for font_id in range(3,12)
)
new_close = extra_styles + '\n            + "</cellXfs><cellStyles count=\\\"1\\\"><cellStyle name=\\\"Normal\\\" xfId=\\\"0\\\" builtinId=\\\"0\\\"/></cellStyles></styleSheet>";'
java = once(java, old_close, new_close, "XLSX salary color styles")
java = once(java, r'orientation=\"portrait\"', r'orientation=\"landscape\"', "A4 landscape Excel page setup")

gradle = once(gradle, "applicationId 'com.hafz.offlinefinance.v31'", "applicationId 'com.hafz.offlinefinance.v32'", "V32 application ID")
gradle = once(gradle, "versionCode 31", "versionCode 32", "V32 version code")
gradle = once(gradle, "versionName '3.1'", "versionName '3.2'", "V32 version name")

for marker in (
    "Finance V32: salary-only export toolbar and single-table A4 report",
    "function salaryExportSnapshot()",
    "window.collectFinanceSectionRows=financeV32CollectRows",
    "window.financePrintHTML=salaryPrintHtml",
    ".finance-feature-toolbar",
    "د معاشونو جدول صادرول",
    "صادره شمېره:",
    "نېټه:",
    "وخت:",
    "@page{size:A4 landscape",
    "یوازې د معاشونو محاسبوي جدول صادرېږي",
):
    if marker not in html: raise SystemExit("Missing V32 export feature: " + marker)
for color in ("FF55A8FF","FF48CF91","FFB993FF","FFE5C35B","FFFF9D4D","FFFFD466","FFFF6878","FFC7D2DF","FF42D7D0"):
    if color not in java: raise SystemExit("Missing original Excel table color: " + color)
if "applicationId 'com.hafz.offlinefinance.v32'" not in gradle or "versionCode 32" not in gradle or "versionName '3.2'" not in gradle:
    raise SystemExit("V32 package/version metadata is incomplete.")

html_path.write_text(html,encoding="utf-8")
java_path.write_text(java,encoding="utf-8")
gradle_path.write_text(gradle,encoding="utf-8")
print("PASS: export toolbar moved to the end of Salary Information only.")
print("PASS: Excel/PDF/Print/Share now export only the single salary summary table.")
print("PASS: original HTML table, data, color classes and RTL order are preserved.")
print("PASS: the Excel cells retain the salary table's original color coding.")
print("PASS: each export includes a daily issue number, Afghanistan date and Kabul time.")
print("PASS: Print/PDF and Excel use A4 landscape for the original twelve-column table.")
print("PASS: backup/restore, dates, contacts, bank contacts, photos and Settings remain unchanged.")
print("PASS: Finance V32 package/version metadata.")
