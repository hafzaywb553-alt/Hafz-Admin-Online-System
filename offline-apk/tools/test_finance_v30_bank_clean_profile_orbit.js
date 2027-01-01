const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root = 'offline-apk';
const html = fs.readFileSync(path.join(root,'app/src/main/assets/index.html'),'utf8');
const gradle = fs.readFileSync(path.join(root,'app/build.gradle'),'utf8');
const image = path.join(root,'app/src/main/assets/profile.jpg');

assert.ok(fs.existsSync(image), 'The supplied profile photo is missing.');
assert.ok(fs.statSync(image).size > 5000, 'The supplied profile photo is unexpectedly small.');

const bankStart = html.indexOf('<section id="bankSection"');
const bankEnd = html.indexOf('</section>', bankStart);
assert.ok(bankStart >= 0 && bankEnd > bankStart, 'The bank page is missing.');
const bankHtml = html.slice(bankStart, bankEnd);
assert.ok(!bankHtml.includes('bank-notice'), 'The full security notice must be removed from the bank page.');
assert.ok(!bankHtml.includes('مهم امنیتي یادښت:'), 'No security warning copy should remain visible in the bank page.');

assert.ok(html.includes('const securityBody='), 'The security explanation must remain available in Settings Help.');
assert.ok(html.includes('bank-security-help-trigger'), 'The Settings Help topic is missing.');
assert.ok(html.includes('openHelpModal(trigger)'), 'The original Settings Help modal behavior must be retained.');
assert.ok(html.includes('financeV29BankSecurityHelpTitle'), 'V29 Settings Help content was removed.');

for (const marker of [
  'Finance V30: clean bank page and animated profile orbit',
  'financeV30HaloRotate',
  'financeV30GoldOrbit',
  'financeV30PhotoGlow',
  '.finance-profile-card::before',
  '.finance-profile-card::after',
  'radial-gradient(circle,#ffd45c',
  'prefers-reduced-motion:reduce',
  'photo.src=\'profile.jpg\'',
  'finance-profile-card'
]) assert.ok(html.includes(marker), 'Missing V30 profile animation: ' + marker);

assert.ok(html.includes('id="bankSection"'), 'The bank page itself must remain.');
assert.ok(html.includes('const BANK_DIRECTORY=['), 'The 11-bank directory must remain.');
assert.ok(html.includes('initializeBankContacts();'), 'Bank contacts initialization must remain.');
assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v30'"));
assert.ok(gradle.includes('versionCode 30'));
assert.ok(gradle.includes("versionName '3.0'"));

console.log('PASS: the entire warning block is gone from the bank page.');
console.log('PASS: the safety Help topic stays in Settings.');
console.log('PASS: profile photo has rotating colored halo, orbiting gold particles and soft glow.');
console.log('PASS: bank directory and all prior application modules are preserved.');
console.log('PASS: V30 package/version metadata.');
