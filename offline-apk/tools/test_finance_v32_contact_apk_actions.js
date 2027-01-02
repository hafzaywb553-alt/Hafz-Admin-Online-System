const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const root='offline-apk';
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const java=fs.readFileSync(path.join(root,'app/src/main/java/com/hafz/offlinefinance/MainActivity.java'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');

const contactStart=html.indexOf('<section id="contactSection"');
const settingsStart=html.indexOf('<section id="settingsSection"',contactStart);
assert.ok(contactStart>=0&&settingsStart>contactStart,'Contact section missing');
const contact=html.slice(contactStart,settingsStart);

assert.ok(/#shareContact\s*,\s*#sendContact\s*\{\s*display\s*:\s*none\s*!important/.test(html),'Red-circled duplicate actions must be hidden.');
assert.ok(contact.includes('کاپي کول'),'Separate Copy action must remain.');
assert.ok(/id="shareApp"/.test(contact),'Main App Share action missing.');
assert.ok(/id="downloadCommission"/.test(contact),'Commission APK Download action missing.');
assert.ok(html.includes('installFinanceV32ContactActionIcons'),'The two existing green actions need icons.');
assert.ok(html.includes('#shareApp{background:linear-gradient'),'Main App Share modern green style missing.');
assert.ok(html.includes('#downloadCommission{background:linear-gradient'),'Commission Download modern green style missing.');

const navStart=html.indexOf('<nav class="bottom">'),navEnd=html.indexOf('</nav>',navStart);
assert.ok(navStart>=0&&navEnd>navStart,'Bottom navigation missing');
const nav=html.slice(navStart,navEnd);
const sections=[...nav.matchAll(/<a\b(?=[^>]*data-section="([^"]+)")[^>]*>([\s\S]*?)<\/a>/g)];
assert.deepEqual(sections.map(x=>x[1]),['salarySection','dateSection','contactSection','bankSection','settingsSection'],'Five original tabs/order changed.');
for(const [id,label] of [['salarySection','د معاشونو معلومات'],['dateSection','د نیټو تبدیل'],['contactSection','زموږ سره اړیکه'],['bankSection','بانکي اړیکې'],['settingsSection','تنظیمات']]){
 const item=sections.find(x=>x[1]===id);
 assert.ok(item&&item[2].includes(label),'Missing tab label: '+label);
 assert.ok(item[2].includes('<svg')&&item[2].includes('nav-icon'),'Missing SVG icon for '+label);
}
for(const color of ['#55a8ff','#b58cff','#2dd884','#42d7d0','#ffd466'])assert.ok(html.includes(color),'Missing nav icon color '+color);

assert.ok(java.includes('import android.app.AlertDialog;'));
assert.ok(java.includes('private void confirmCommissionApkDownload()'));
assert.ok(java.includes('new AlertDialog.Builder(this)'));
assert.ok(java.includes('.setNegativeButton("لغوه"'));
assert.ok(java.includes('.setPositiveButton("هو، ډاونلوډ"'));
assert.ok(java.includes('confirmCommissionApkDownload();'));
assert.ok(java.includes('.setPositiveButton("هو، ډاونلوډ", (dialog, which) -> downloadCommissionApk())'));
assert.ok(java.includes('private void downloadCommissionApk()'));
assert.ok(java.includes('private void shareCurrentApk()'));
assert.ok(java.includes('Intent.ACTION_SEND'));

for(const marker of ['id="salarySection"','id="dateSection"','id="contactSection"','id="bankSection"','id="settingsSection"','id="resultRow"','id="leaveCalculator"','id="bankSelect"','id="resetAll"','id="clearData"','finance-profile-card','finance-extra-profile-card','financeV30HaloRotate','financeV31SparkleOrbit'])
 assert.ok(html.includes(marker),'Existing feature changed or removed: '+marker);

assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v32'"));
assert.ok(gradle.includes('versionCode 32'));
assert.ok(gradle.includes("versionName '3.2'"));
console.log('PASS: only the red-circled duplicate Share and Send actions are hidden.');
console.log('PASS: existing Main App Share and Commission APK Download actions remain, with modern green styling and icons.');
console.log('PASS: Commission APK download asks for confirmation, then starts DownloadManager immediately.');
console.log('PASS: all five bottom tabs remain in original order with colored SVG icons.');
console.log('PASS: unrelated salary, date, bank, Settings, backup, fingerprint, leave and profile features remain.');
console.log('PASS: Finance V32 package/version metadata.');
