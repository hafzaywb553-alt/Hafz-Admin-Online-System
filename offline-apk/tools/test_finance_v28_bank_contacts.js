const assert = require('node:assert/strict');
const fs = require('node:fs');

const html = fs.readFileSync(process.argv[2] || 'offline-apk/app/src/main/assets/index.html', 'utf8');
const java = fs.readFileSync(process.argv[3] || 'offline-apk/app/src/main/java/com/hafz/offlinefinance/MainActivity.java', 'utf8');
const gradle = fs.readFileSync(process.argv[4] || 'offline-apk/app/build.gradle', 'utf8');

const navStart = html.indexOf('<nav class="bottom">');
const navEnd = html.indexOf('</nav>', navStart);
assert.ok(navStart >= 0 && navEnd > navStart, 'Bottom navigation is missing.');
const nav = html.slice(navStart, navEnd);
const sections = [...nav.matchAll(/<a\b[^>]*data-section="([^"]+)"/g)].map(m => m[1]);
assert.deepEqual(
  sections,
  ['salarySection', 'dateSection', 'contactSection', 'bankSection', 'settingsSection'],
  'V28 must keep the original sections and insert Bank Contacts after Contact.'
);

const contactPos = html.indexOf('<section id="contactSection"');
const bankPos = html.indexOf('<section id="bankSection"');
const settingsPos = html.indexOf('<section id="settingsSection"');
assert.ok(contactPos >= 0 && bankPos > contactPos && settingsPos > bankPos,
  'Bank section must be physically placed after Contact and before Settings.');
assert.equal((html.match(/id="bankSection"/g) || []).length, 1, 'Exactly one bank section is required.');
assert.ok(html.includes('grid-template-columns:repeat(5,minmax(0,1fr))'),
  'The five-tab bottom navigation layout is missing.');

const bankStart = html.indexOf('const BANK_DIRECTORY=[');
const bankEnd = html.indexOf('\n];', bankStart);
assert.ok(bankStart >= 0 && bankEnd > bankStart, 'Official bank data directory was not installed.');
const bankData = html.slice(bankStart, bankEnd);
const bankIds = [...bankData.matchAll(/\{id:'([^']+)'/g)].map(m => m[1]);
assert.deepEqual(bankIds, [
  'bma','pashtany','newkabul','azizi','aib','iba','maiwand','aub','fmfb','ghazanfar','nbp'
], 'The bank directory must contain the 11 DAB-listed operational banks without duplicates.');

for (const marker of [
  "id:'bma',name:'بانک ملي افغان'",
  "id:'pashtany',name:'پښتني بانک'",
  "id:'newkabul',name:'نوی کابل بانک'",
  "id:'azizi',name:'عزیزي بانک'",
  "id:'aib',name:'افغانستان نړیوال بانک (AIB)'",
  "id:'iba',name:'اسلامي بانک افغانستان'",
  "id:'maiwand',name:'میوند بانک'",
  "id:'aub',name:'افغان یونایټډ بانک'",
  "id:'fmfb',name:'د افغانستان لومړی مایکروفایننس بانک (FMFB-A)'",
  "id:'ghazanfar',name:'غزنفر بانک'",
  "id:'nbp',name:'نیشنل بانک آف پاکستان – کابل څانګه'",
  "phone:'+93202102119'",
  "email:'info@pashtanybank.com'",
  "phone:'+93791600800'",
  "email:'customerservice@azizibank.af'",
  "phone:'+93202551700'",
  "email:'info@ibafg.af'",
  "email:'info@maiwandbank.com'",
  "whatsapp:'93704080808'",
  "whatsapp:'93790010104'",
  "whatsapp:'93798786786'",
  "email:'info@nbp.com.af'"
]) assert.ok(bankData.includes(marker), 'Missing verified bank directory data: ' + marker);
assert.ok(!bankData.includes("93700001111"), 'Placeholder WhatsApp number must never be included.');
assert.equal((bankData.match(/whatsapp:'[0-9]+'/g)||[]).length, 3,
  'Only the three officially published WhatsApp contacts may be enabled.');
assert.ok(html.includes('دا د بانک رسمي SMS Banking خدمت نه دی'),
  'The SMS composer must clearly state that SMS Banking availability is not guaranteed.');


for (const marker of [
  'id="bankSelect"',
  'id="bankAccount"',
  'id="bankOwner"',
  'id="bankRequestType"',
  'id="bankMessage"',
  'id="bankTableRows"',
  'function bankRequestDescription()',
  'function updateBankMessage()',
  'function bankSendWhatsApp()',
  'function bankSendSms()',
  'function bankSendEmail()',
  'function bankCall()',
  'function bankOpenWebsite()',
  'function initializeBankContacts()',
  "initializeBankContacts();",
  'NativeApp.composeSms(bank.sms,message)',
  'NativeApp.composeEmail(bank.email,subject,message)',
  'https://wa.me/'
]) assert.ok(html.includes(marker), 'Missing bank contact UI or action: ' + marker);

for (const phrase of [
  'اوسنۍ موجودي',
  'وروستۍ داخل شوې حواله',
  'وروستۍ وتلې حواله',
  'د وروستیو پنځو حسابي حرکتونو',
  'PIN',
  'پاسورډ',
  'OTP',
  'CVV'
]) assert.ok(html.includes(phrase), 'Missing bank request or safety content: ' + phrase);

assert.ok(!/bindData\(['"]bank(?:Select|Account|Owner|Message)/.test(html),
  'The account number and bank request must not be bound to local persistence.');
assert.ok(!html.includes("localStorage.setItem('bankAccount'"),
  'The account number must never be stored by the bank section.');

for (const marker of [
  'else if (path.contains("banks")) section = "bankSection";',
  'private void composeSms(String number, String message)',
  'private void composeEmail(String address, String subject, String message)',
  'public void composeSms(String number, String message)',
  'public void composeEmail(String address, String subject, String message)',
  'Intent.ACTION_SENDTO',
  'Uri.parse("smsto:" + recipient)',
  'Uri.fromParts("mailto", recipient, null)',
  'Intent.EXTRA_TEXT'
]) assert.ok(java.includes(marker), 'Missing native Android bank composer support: ' + marker);

assert.ok(!java.includes('SmsManager.sendTextMessage'),
  'The app must not silently send SMS without user review.');
assert.ok(!java.includes('sendTextMessage('),
  'The app must not silently send SMS without user review.');
assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v28'"));
assert.ok(gradle.includes('versionCode 28'));
assert.ok(gradle.includes("versionName '2.8'"));

console.log('PASS: five-tab order and bank section placement.');
console.log('PASS: all 11 Afghanistan banks and verified public channels are listed.');
console.log('PASS: balance, incoming transfer, outgoing transfer and statement templates.');
console.log('PASS: account number is ephemeral and not attached to local storage.');
console.log('PASS: WhatsApp, SMS, email, call and website actions use user-confirmed Android composers.');
console.log('PASS: V28 package/version metadata.');
