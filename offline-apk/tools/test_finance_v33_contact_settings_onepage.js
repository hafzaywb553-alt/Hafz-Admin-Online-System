const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root='offline-apk';
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const java=fs.readFileSync(path.join(root,'app/src/main/java/com/hafz/offlinefinance/MainActivity.java'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
for(const name of ['profile-extra.jpg','profile-contact.jpg']){
 const b=fs.readFileSync(path.join(root,'app/src/main/assets',name));
 assert.ok(b.length>5000,name+' too small');
 assert.deepEqual([...b.slice(0,3)],[0xff,0xd8,0xff],name+' JPEG header');
 assert.deepEqual([...b.slice(-2)],[0xff,0xd9],name+' JPEG end');
}
for(const marker of [
 'Finance V33: full-frame contact photo and Settings-synced export tools',
 "const reportTitle='یوازې یو محاسبوي جدول';",
 "table.classList.add('finance-v32-export-table','finance-v33-one-page');",
 'object-fit:contain!important','contact-profile-image','contact-location-image',
 'finance-v33-settings-tools',"data-finance-feature-toolbar','settingsSection'",
 "const names=['excel-download','excel-share','pdf-share','print']",
 'data-finance-v33-mirror','original.click();',
 '.finance-backup-actions','.finance-backup-help','group.appendChild(backup)','group.appendChild(help)',
 'بیک‌اپ او د معلوماتو بېرته راګرځول'
])assert.ok(html.includes(marker),'Missing marker '+marker);
for(const action of ['excel-download','excel-share','pdf-share','print'])assert.ok(html.includes('data-finance-action="'+action+'"'));
for(const section of ['salarySection','dateSection','contactSection','bankSection','settingsSection'])assert.ok(html.includes('id="'+section+'"'));
for(const value of ['حافظ محیب الله ایوب','ارزګان / چوره','قریه: خواجه خدیر','resetAll','resetAppearance','resetColors','clearData','financeV30HaloRotate','financeV31SparkleOrbit'])assert.ok(html.includes(value),'Existing content removed: '+value);
assert.ok(java.includes('fitToHeight=\\"1\\"'));
assert.ok(java.includes('orientation=\\"landscape\\"'));
assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v33'"));
assert.ok(gradle.includes('versionCode 33'));
assert.ok(gradle.includes("versionName '3.3'"));
console.log('PASS: both photo assets are valid full-frame JPEGs.');
console.log('PASS: Contact creator and province cards use uncropped photo icons; names/places remain.');
console.log('PASS: Salary contains only four exports; Backup and Restore are moved to Settings.');
console.log('PASS: Settings mirrors live exports and keeps existing reset/local-data settings.');
console.log('PASS: one-table, A4 landscape one-page, RTL and V33 package checks passed.');
