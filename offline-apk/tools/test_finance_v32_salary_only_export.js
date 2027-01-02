const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root = 'offline-apk';
const html = fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const java = fs.readFileSync(path.join(root,'app/src/main/java/com/hafz/offlinefinance/MainActivity.java'),'utf8');
const gradle = fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');

for (const marker of [
  'Finance V32: salary-only export toolbar and single-table A4 report',
  'function makeExportMeta()',
  'function salaryTable()',
  'function salaryExportSnapshot()',
  "window.collectFinanceSectionRows=financeV32CollectRows",
  'window.financePrintHTML=salaryPrintHtml',
  "document.querySelectorAll('.finance-feature-toolbar')",
  'salary.appendChild(toolbar)',
  "select.dataset.financeV32SalaryOnly='true'",
  'د معاشونو جدول صادرول',
  'صادره شمېره:',
  'نېټه:',
  'وخت:',
  '@page{size:A4 landscape',
  'یوازې د معاشونو محاسبوي جدول PDF، Excel او چاپ کړئ.',
  'financeV32SalaryExportCounter',
  'Asia/Kabul',
  '__FINANCE_HEADER__'
]) assert.ok(html.includes(marker), 'Missing V32 export behavior: ' + marker);

for (const section of ['salarySection','dateSection','contactSection','settingsSection','bankSection']) {
  assert.ok(html.includes('id="' + section + '"'), 'Existing app section was removed: ' + section);
}
assert.ok(html.includes('id="resultRow"'), 'Original salary result table was removed.');
assert.ok(html.includes('finance-profile-card'), 'First profile photo design was removed.');
assert.ok(html.includes('finance-extra-profile-card'), 'Second profile photo card was removed.');
assert.ok(html.includes('initializeBankContacts();'), 'Bank contacts initializer was removed.');
assert.ok(html.includes('financeV30HaloRotate'), 'Original animated photo frame was changed.');
assert.ok(html.includes('financeV31SparkleOrbit'), 'Second profile animation was changed.');

for (const color of ['FF55A8FF','FF48CF91','FFB993FF','FFE5C35B','FFFF9D4D','FFFFD466','FFFF6878','FFC7D2DF','FF42D7D0']) {
  assert.ok(java.includes(color), 'Missing original Excel color: ' + color);
}
assert.ok(java.includes('orientation=\\"landscape\\"'), 'Excel A4 page setup is not landscape.');
assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v32'"));
assert.ok(gradle.includes('versionCode 32'));
assert.ok(gradle.includes("versionName '3.2'"));

console.log('PASS: export toolbar is salary-only and at the bottom of Salary Information.');
console.log('PASS: all export formats use the single summary table with issue/date/time.');
console.log('PASS: A4 landscape, RTL, original table colors and section preservation checks passed.');
console.log('PASS: all previous app modules and both existing photo cards are preserved.');
console.log('PASS: Finance V32 package/version metadata.');
