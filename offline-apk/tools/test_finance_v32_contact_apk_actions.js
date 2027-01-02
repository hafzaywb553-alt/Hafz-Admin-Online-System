const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');

const root='offline-apk';
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const java=fs.readFileSync(path.join(root,'app/src/main/java/com/hafz/offlinefinance/MainActivity.java'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');

const contactStart=html.indexOf('<section id="contactSection"');
const settingsStart=html.indexOf('<section id="settingsSection"',contactStart);
assert.ok(contactStart>=0&&settingsStart>contactStart,'Contact section missing');
const contact=html.slice(contactStart,settingsStart);

for(const id of ['shareContact','sendContact','shareApp','downloadCommission']){
  assert.equal((contact.match(new RegExp('id="'+id+'"','g'))||[]).length,1,'Expected one original contact action: '+id);
}
assert.ok(html.includes('#shareContact,#sendContact{display:none!important}'),'The two red-circled buttons are not hidden.');
assert.ok(contact.includes('کاپي کول'),'The separate Copy action must remain visible.');
assert.ok(contact.includes('اصلي اپ شریکول'),'The existing Main App Share action is missing.');
assert.ok(contact.includes('د کره کمیسیون د فورمو اپ ډاونلوډ'),'The existing Commission APK action is missing.');
assert.ok(html.includes('#shareApp{background:linear-gradient'),'Main App Share styling is missing.');
assert.ok(html.includes('#downloadCommission{background:linear-gradient'),'Commission download styling is missing.');
assert.ok(html.includes('installFinanceV32ContactActionIcons'),'The two green buttons are missing their SVG icon installer.');
assert.ok(html.includes("addIcon(share,'<svg")&&html.includes("addIcon(download,'<svg"),'App action SVG icons were not attached.');

const navStart=html.indexOf('<nav class="bottom">');
const navEnd=html.indexOf('</nav>',navStart);
assert.ok(navStart>=0&&navEnd>navStart,'Bottom navigation missing');
const nav=html.slice(navStart,navEnd);
const sections=[...nav.matchAll(/<a\b(?=[^>]*data-section="([^"]+)")[^>]*>([\s\S]*?)<\/a>/g)];
assert.deepEqual(sections.map(x=>x[1]),[
  'salarySection','dateSection','contactSection','bankSection','settingsSection'
],'Five original navigation items/order must stay unchanged.');
for(const [id,label] of [
 ['salarySection','د معاشونو معلومات'],
 ['dateSection','د نیټو تبدیل'],
 ['contactSection','زموږ سره اړیکه'],
 ['bankSection','بانکي اړیکې'],
 ['settingsSection','تنظیمات']
]){
  const item=sections.find(x=>x[1]===id);
  assert.ok(item&&item[2].includes(label),'Missing nav label: '+label);
  assert.ok(item[2].includes('<svg')&&item[2].includes('nav-icon'),'Missing SVG nav icon for '+label);
}
for(const color of ['#55a8ff','#b58cff','#2dd884','#42d7d0','#ffd466'])assert.ok(html.includes(color),'Missing nav icon color '+color);

assert.ok(java.includes('import android.app.AlertDialog;'));
assert.ok(java.includes('private void confirmCommissionApkDownload()'));
assert.ok(java.includes('new AlertDialog.Builder(this)'));
assert.ok(java.includes('.setNegativeButton("لغوه"'));
assert.ok(java.includes('.setPositiveButton("هو، ډاونلوډ"'));
assert.ok(java.includes('confirmCommissionApkDownload();'));
assert.ok(java.includes('.setPositiveButton("هو، ډاونلوډ", (dialog, which) -> downloadCommissionApk())'));
assert.ok(java.includes('MainActivity.this.confirmCommissionApkDownload()'),'The existing native bridge must ask for confirmation.');
assert.ok(java.includes('private void downloadCommissionApk()'));
assert.ok(java.includes('private void shareCurrentApk()'));
assert.ok(java.includes('Intent.ACTION_SEND'));

for(const marker of [
 'id="salarySection"','id="dateSection"','id="contactSection"','id="bankSection"','id="settingsSection"',
 'id="resultRow"','id="leaveCalculator"','id="bankSelect"','id="resetAll"','id="clearData"',
 'finance-profile-card','finance-extra-profile-card','financeV30HaloRotate','financeV31SparkleOrbit'
])assert.ok(html.includes(marker),'Existing feature was changed or removed: '+marker);

assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v32'"));
assert.ok(gradle.includes('versionCode 32'));
assert.ok(gradle.includes("versionName '3.2'"));

console.log('PASS: only the two red-circled contact buttons are hidden; Copy remains.');
console.log('PASS: the two existing green APK actions are styled and have SVG icons.');
console.log('PASS: Commission APK download requires confirmation before DownloadManager starts.');
console.log('PASS: all five bottom tabs stay in order, with SVG icons visible above their labels.');
console.log('PASS: all other finance modules and settings remain.');
console.log('PASS: Finance V32 package/version metadata.');
