const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root='offline-apk';
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const java=fs.readFileSync(path.join(root,'app/src/main/java/com/hafz/offlinefinance/MainActivity.java'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');

assert.ok(html.includes('Finance V34: explicit Urzugan province label'));
assert.ok(html.includes('<span class="contact-label">ولایت</span><b class="contact-value contact-location">ارزګان</b><small>ولسوالۍ: چوره · قریه: خواجه خدیر</small>'));
assert.ok(!html.includes('ارزګان / چوره'));
assert.ok(html.includes('حافظ محیب الله ایوب'));
assert.ok(html.includes('ولایت: ارزګان | ولسوالۍ: چوره | قریه: خواجه خدیر') || java.includes('ولایت: ارزګان | ولسوالۍ: چوره | قریه: خواجه خدیر'));

for(const marker of [
  'Finance V33: full-frame contact photo and Settings-synced export tools',
  'object-fit:contain!important',
  'contact-profile-image',
  'contact-location-image',
  'finance-v33-settings-tools',
  'finance-v33-one-page',
  'finance-v32-export-table',
  'یوازې یو محاسبوي جدول',
  'د معاشونو جدول صادرول',
  'data-finance-v33-mirror',
  'بیک‌اپ او د معلوماتو بېرته راګرځول'
]) assert.ok(html.includes(marker),'Missing preserved V33 feature: '+marker);

for(const action of ['excel-download','excel-share','pdf-share','print']) {
  assert.ok(html.includes('data-finance-action="'+action+'"'),'Missing salary export '+action);
}
for(const section of ['salarySection','dateSection','contactSection','bankSection','settingsSection']) {
  assert.ok(html.includes('id="'+section+'"'),'Missing existing section '+section);
}
for(const value of ['resetAll','resetAppearance','resetColors','clearData','financeV30HaloRotate','financeV31SparkleOrbit']) {
  assert.ok(html.includes(value),'Existing setting or photo feature removed: '+value);
}

assert.ok(java.includes('fitToHeight=\\\\\"1\\\\\"'));
assert.ok(java.includes('orientation=\\\\\"landscape\\\\\"'));
assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v34'"));
assert.ok(gradle.includes('versionCode 34'));
assert.ok(gradle.includes("versionName '3.4'"));

console.log('PASS: Contact card gives the exact province name ارزګان.');
console.log('PASS: District and village remain clearly separate.');
console.log('PASS: supplied photo stays full-frame and uncropped in Contact and Settings.');
console.log('PASS: salary-only single-page export and Settings-linked tools remain.');
console.log('PASS: all existing sections, settings and local backup controls are preserved.');
console.log('PASS: Finance V34 package 3.4 (34).');
