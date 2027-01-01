const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const root='offline-apk',html=fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const java=fs.readFileSync(path.join(root,'app/src/main/java/com/hafz/offlinefinance/MainActivity.java'),'utf8');
const gradle=fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
const first=path.join(root,'app/src/main/assets/profile.jpg'),second=path.join(root,'app/src/main/assets/profile-extra.jpg');
assert.ok(fs.existsSync(first),'Original photo missing');assert.ok(fs.existsSync(second),'Second photo missing');
assert.ok(fs.statSync(second).size>5000,'Second photo asset too small');
for(const x of ['Finance V30: clean bank page and animated profile orbit','financeV30HaloRotate','financeV30GoldOrbit',"photo.src='profile.jpg'"])
 assert.ok(html.includes(x),'First profile look or effects missing: '+x);
for(const x of ['Finance V31: second independent profile photo with Save As','finance-extra-profile-card','finance-extra-photo-stage',
 "photo.src='profile-extra.jpg'",'financeV31FrameColor','financeV31FrameOrbit','financeV31SparkleOrbit','عکس ډاونلوډ','settingsSection.appendChild(card)'])
 assert.ok(html.includes(x),'Second photo UI missing: '+x);
for(const x of ['EXTRA_PROFILE_PHOTO_SAVE_REQUEST','Intent.ACTION_CREATE_DOCUMENT','Hafiz-Profile-Photo-2.jpg',
 'getAssets().open("profile-extra.jpg")','downloadExtraProfilePhoto()','requestExtraProfilePhotoSave()','writeExtraProfilePhoto(data.getData())'])
 assert.ok(java.includes(x),'Save As implementation missing: '+x);
assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v31'"));
assert.ok(gradle.includes('versionCode 31'));assert.ok(gradle.includes("versionName '3.1'"));
console.log('PASS: first photo and original V30 lighting are preserved.');
console.log('PASS: second photo is appended to the end of Settings with a separate animated design.');
console.log('PASS: Android Save As button and native photo-copy implementation.');
console.log('PASS: V31 metadata.');
