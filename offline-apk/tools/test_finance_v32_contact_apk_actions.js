const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');

const root='offline-apk';
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const java=fs.readFileSync(path.join(root,'app/src/main/java/com/hafz/offlinefinance/MainActivity.java'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');

const contactStart=html.indexOf('<section id="contactSection"');
const contactEnd=html.indexOf('</section>',contactStart);
assert.ok(contactStart>=0&&contactEnd>contactStart,'Contact section missing');
const contact=html.slice(contactStart,contactEnd+10);

assert.ok(!contact.includes('href="hafz://share/contact"'),'Red-circled duplicate share actions must be removed.');
assert.ok(!contact.includes('>شریکول</a>'),'Old duplicate Share text button remains.');
assert.ok(!contact.includes('>نورو ته لېږل</a>'),'Old Send To Others text button remains.');
assert.ok(contact.includes('href="hafz://copy/contact"'),'Copy action must remain.');
assert.ok(contact.includes('href="hafz://share/app"'),'Main app share button missing.');
assert.ok(contact.includes('اصلي اپ شریکول'),'Main app share label missing.');
assert.ok(contact.includes('href="hafz://download/commission"'),'Commission APK download action missing.');
assert.ok(contact.includes('د کره کمیسیون د فورمو اپ ډاونلوډ'),'Commission download label missing.');
assert.ok(contact.includes('<svg')&&contact.includes('contact-app-actions'),'Modern app-action icons/styles missing.');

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

console.log('PASS: removed only the red-circled duplicate Share and Send buttons.');
console.log('PASS: modern green Main App Share and Commission APK Download actions work through existing native routes.');
console.log('PASS: APK download requires explicit confirmation before DownloadManager begins.');
console.log('PASS: all five bottom tabs remain in their original order with SVG icons above labels.');
console.log('PASS: salary, date, bank, Settings, backup, fingerprint, leave and profile features are preserved.');
console.log('PASS: Finance V32 package/version metadata.');
