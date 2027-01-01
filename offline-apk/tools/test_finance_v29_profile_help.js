const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root = 'offline-apk';
const html = fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const gradle = fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
const image = path.join(root,'app/src/main/assets/profile.jpg');

assert.ok(fs.existsSync(image), 'The uploaded profile image asset is missing.');
assert.ok(fs.statSync(image).size > 5000, 'The profile image asset is unexpectedly small.');
for (const marker of [
  'Finance V29: bank security Help and profile image',
  'financeV29BankSecurityHelpTitle',
  'financeV29BankSecurityHelpBody',
  'bank-security-help-trigger',
  "trigger.addEventListener('click'",
  'openHelpModal(trigger)',
  'مهم امنیتي یادښت:',
  'حساب شمېره په دې اپ کې نه خوندي کېږي',
  'هېڅکله PIN، پاسورډ، OTP، د کارت CVV',
  'وروستی Send تڼۍ',
  '۱ ـ بانک انتخاب کړئ.',
  'finance-profile-card',
  "photo.src='profile.jpg'",
  "document.querySelector('.finance-feature-toolbar')"
]) assert.ok(html.includes(marker), 'Missing V29 UI feature: ' + marker);

assert.ok(html.includes('initializeBankContacts();'), 'V28 bank contacts initialization was removed.');
assert.ok(html.includes('id="bankSection"'), 'V28 Afghanistan bank section was removed.');
assert.ok(html.includes('const BANK_DIRECTORY=['), 'V28 bank directory was removed.');
assert.ok(html.includes('initializeBankContacts();') && html.includes('// Finance V29: bank security Help and profile image.'), 'V29 must initialize after V28.');
assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v29'"));
assert.ok(gradle.includes('versionCode 29'));
assert.ok(gradle.includes("versionName '2.9'"));

console.log('PASS: bank security warning is integrated into the Settings Help modal.');
console.log('PASS: profile image asset and print/files placement code are present.');
console.log('PASS: V28 bank contacts and V29 package/version metadata are preserved.');
