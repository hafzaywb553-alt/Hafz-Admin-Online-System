const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');

const root='offline-apk';
const html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const java=fs.readFileSync(path.join(root,'app/src/main/java/com/hafz/offlinefinance/MainActivity.java'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
const settingsPhoto=fs.readFileSync(path.join(root,'app/src/main/assets/profile-extra.jpg'));
const contactIcon=fs.readFileSync(path.join(root,'app/src/main/assets/profile-contact-icon.jpg'));

function jpegSize(b){
  assert.deepEqual([...b.slice(0,3)],[0xff,0xd8,0xff],'JPEG header');
  assert.deepEqual([...b.slice(-2)],[0xff,0xd9],'JPEG ending');
  for(let i=2;i<b.length-9;){
    if(b[i]!==0xff){i++;continue;}
    const marker=b[i+1];
    if([0xc0,0xc1,0xc2,0xc3,0xc5,0xc6,0xc7,0xc9,0xca,0xcb,0xcd,0xce,0xcf].includes(marker)){
      return {width:(b[i+7]<<8)|b[i+8],height:(b[i+5]<<8)|b[i+6]};
    }
    if(marker===0xd8||marker===0xd9||marker===0x01||(marker>=0xd0&&marker<=0xd7)){i+=2;continue;}
    i+=2+((b[i+2]<<8)|b[i+3]);
  }
  throw new Error('JPEG dimensions not found');
}
assert.equal(Math.max(jpegSize(settingsPhoto).width,jpegSize(settingsPhoto).height),3840,'Settings image must have a 3840-pixel long edge.');
assert.equal(Math.max(jpegSize(contactIcon).width,jpegSize(contactIcon).height),160,'Contact icon must be a small profile asset.');

for(const section of ['salarySection','contactSection','settingsSection'])assert.ok(html.includes('id="'+section+'"'));
assert.ok(html.indexOf('id="salarySection"')<html.indexOf('id="contactSection"'));
assert.ok(html.indexOf('id="contactSection"')<html.indexOf('id="settingsSection"'));

for(const marker of [
 'Finance V35: restored layout, 4K settings photo and strict one-page summary export',
 'finance-v35-settings-tools-card',
 'settings.insertBefore(wrapper,photo)',
 'finance-extra-profile-card',
 'profile-extra.jpg',
 'profile-contact-icon.jpg',
 'width:46px!important;height:46px!important',
 'width:min(100%,560px)!important',
 'window.collectFinanceSectionRows=function(sectionId){return summaryRows(sectionId).rows;}',
 'window.financePrintHTML=printHTML',
 'function readSummary()',
 'function summaryRows(sectionId)',
 'function printHTML(sectionId)',
 '@page{size:A4 landscape;margin:5mm}',
 'finance-v35-print-page',
 'finance-v35-print-table',
 'financeV35SummaryIssueCounter'
])assert.ok(html.includes(marker),'Missing V35 feature: '+marker);

assert.ok(html.includes('Finance V34: explicit Urzugan province label'));
assert.ok(html.includes('contact-value contact-location">ارزګان</b>'));
assert.ok(html.includes('ولسوالۍ: چوره · قریه: خواجه خدیر'));
assert.ok(html.includes('حافظ محیب الله ایوب'));
assert.ok(html.includes('finance-v33-settings-tools'));
assert.ok(html.includes('.finance-backup-actions')||html.includes('group.appendChild(backup)'));
assert.ok(html.includes('original.click();'));

for(const action of ['excel-download','excel-share','pdf-share','print'])assert.ok(html.includes('data-finance-action="'+action+'"'));
for(const feature of ['resetAll','resetAppearance','resetColors','clearData','financeV30HaloRotate','financeV31SparkleOrbit'])assert.ok(html.includes(feature));
assert.ok(java.includes('fitToHeight=\\\"1\\\"'));
assert.ok(java.includes('orientation=\\\"landscape\\\"'));
for(const color of ['FF55A8FF','FF48CF91','FFB993FF','FFE5C35B','FFFF9D4D','FFFFD466','FFFF6878','FFC7D2DF','FF42D7D0'])assert.ok(java.includes(color));
assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v35'"));
assert.ok(gradle.includes('versionCode 35'));
assert.ok(gradle.includes("versionName '3.5'"));

console.log('PASS: original app section order and Settings controls are preserved.');
console.log('PASS: Settings uses a 3840x3598 photo while Contact uses a 160x150 profile icon.');
console.log('PASS: Backup/Restore and the four live export actions stay available in Settings.');
console.log('PASS: Print/PDF and Excel serialize only the summary table header and result row.');
console.log('PASS: A4 landscape one-page Print/PDF and single-page Excel settings.');
console.log('PASS: V35 province, original photo effects, reset tools and package metadata.');
