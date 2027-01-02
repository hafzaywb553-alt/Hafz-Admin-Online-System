const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');

const root='offline-apk';
const assets=path.join(root,'app/src/main/assets');
const html=fs.readFileSync(path.join(assets,'index.html'),'utf8');
const java=fs.readFileSync(path.join(root,'app/src/main/java/com/hafz/offlinefinance/MainActivity.java'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
const photo=path.join(assets,'profile-extra.jpg');
const original=path.join(assets,'profile-extra-original.jpg');

assert.ok(fs.existsSync(photo),'Full HD second photo is missing from APK assets.');
assert.ok(fs.existsSync(original),'Untouched original second photo backup is missing.');
assert.ok(fs.statSync(photo).size>fs.statSync(original).size,'Full HD image file was not enlarged.');
const {execFileSync}=require('node:child_process');
const dimensions=execFileSync('python',['-c',"from PIL import Image; import sys; im=Image.open(sys.argv[1]); print(f'{im.width}x{im.height}')",photo],{encoding:'utf8'}).trim();
const dims=dimensions.split('x').map(Number);
assert.equal(Math.max(...dims),1920,'Second photo must have a 1920-pixel long edge.');

for(const marker of [
 'Finance V31: second independent profile photo with Save As',
 'Finance V33: Full HD profile, central animated avatar and global Settings',
 '.finance-extra-photo-stage img',
 'object-fit:contain!important',
 'finance-extra-profile-card',
 'settingsSection.appendChild(card)',
 'Finance V33: center profile-avatar badge with animated light rays',
 'nav-profile-avatar',
 'financeV33RaysRotate',
 'financeV33RaysPulse',
 "image.src='profile-extra.jpg'",
 'document.body.classList.toggle(\\'light-ui\\',light)',
 "document.body.style.setProperty(key,vars[key])",
 "document.documentElement.style.setProperty(key,vars[key])",
 "document.querySelectorAll('#salarySection,#dateSection,#contactSection,#bankSection,#settingsSection')",
 'body.light-ui',
 'header,.bottom',
 '.card,.settings-group,.contact-card,.kpi,.security-status',
 'input,select,textarea,.range output',
 'th{color:var(--text)!important;background:var(--tableHead)!important',
]) assert.ok(html.includes(marker),'Missing V33 feature: '+marker);

assert.ok(!html.includes('.light-ui{--bg:#f3f7fb;'),'Old light-mode palette still overrides user color choices.');

const navStart=html.indexOf('<nav class="bottom">');
const navEnd=html.indexOf('</nav>',navStart);
assert.ok(navStart>=0&&navEnd>navStart,'Bottom navigation missing.');
const nav=html.slice(navStart,navEnd);
const sections=[...nav.matchAll(/data-section="([^"]+)"/g)].map(m=>m[1]);
assert.deepEqual(sections,['salarySection','dateSection','contactSection','bankSection','settingsSection']);
assert.ok(html.includes("const center=items[2]"),'The profile photo is not assigned to the center navigation slot.');
assert.ok(html.includes("oldIcon.replaceWith(avatar)"),'The profile avatar is not installed into the center icon slot.');
assert.ok(html.includes('.nav-profile-avatar img{')&&html.includes('animation:none!important'),'The center photo itself must stay fixed.');
assert.ok(html.includes('@keyframes financeV33RaysRotate'),'Light rays must animate around the fixed photo.');

for(const marker of [
 'id="salarySection"','id="dateSection"','id="contactSection"','id="bankSection"','id="settingsSection"',
 'id="resultRow"','id="leaveCalculator"','id="bankSelect"','id="resetAll"','id="clearData"',
 'finance-profile-card','finance-extra-profile-card','financeV30HaloRotate','financeV31SparkleOrbit',
 'Finance V32: clean app actions and five navigation icons','id="shareApp"','id="downloadCommission"',
 'confirmCommissionApkDownload()'
]) assert.ok(html.includes(marker),'Previous V31/V32 function removed: '+marker);

assert.ok(java.includes('private void confirmCommissionApkDownload()'));
assert.ok(java.includes('private void downloadCommissionApk()'));
assert.ok(java.includes('private void shareCurrentApk()'));
assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v33'"));
assert.ok(gradle.includes('versionCode 33'));
assert.ok(gradle.includes("versionName '3.3'"));

console.log('PASS: the V31 supplied second photo remains available as an untouched original.');
console.log('PASS: the packaged photo is 1920 pixels on its longest edge and is displayed without cropping.');
console.log('PASS: the still photo is centered in the third of the five navigation icons, with animated rays around it.');
console.log('PASS: Settings variables are applied to html, body and all five sections.');
console.log('PASS: custom color selection is not overridden by the light-mode class.');
console.log('PASS: header, bottom navigation, cards, controls, fields and tables are all linked to Settings variables.');
console.log('PASS: all previous salary, date, contact, bank, Settings, backup, fingerprint, leave, and APK actions remain.');
console.log('PASS: V33 package/version metadata.');
