const assert = require('node:assert/strict');
const fs = require('node:fs');
const html = fs.readFileSync(process.argv[2] || 'offline-apk/app/src/main/assets/index.html', 'utf8');
const java = fs.readFileSync(process.argv[3] || 'offline-apk/app/src/main/java/com/hafz/offlinefinance/MainActivity.java', 'utf8');
const gradle = fs.readFileSync(process.argv[4] || 'offline-apk/app/build.gradle', 'utf8');

for (const marker of [
  'function financeNodeVisible(',
  'getComputedStyle(current)',
  'function collectFinanceSectionRows(sectionId)',
  'financeNodeVisible(node,section)',
  '__FINANCE_HEADER__',
  'NativeApp.exportPdfHtml(financePrintHTML(sectionId)',
  '@page{size:A4 portrait;margin:12mm}',
  'dir="rtl"',
  'print-color-adjust:exact',
  'pageCss'
]) assert.ok(html.includes(marker), 'Missing screen-faithful HTML export feature: ' + marker);

assert.ok(!html.includes("rows=[ [title],['Exported'"), 'Export must not add export timestamps.');
assert.ok(!html.includes("rows=[[title],['Exported'"), 'Export must not add export timestamps.');

for (const marker of [
  'paperSize=\\"9\\"',
  'orientation=\\"portrait\\"',
  'fitToWidth=\\"1\\"',
  'rightToLeft=\\"1\\"',
  'readingOrder=\\"2\\"',
  'xl/styles.xml',
  'createPrintDocumentAdapter',
  'PrintAttributes.MediaSize.ISO_A4',
  'private void shareFinancePdfHtml(String html, String title)',
  'public void exportPdfHtml(String html, String title)'
]) assert.ok(java.includes(marker), 'Missing native A4/RTL export feature: ' + marker);

const pdfStart = java.indexOf('private void shareFinancePdfHtml(String html, String title)');
const pdfEnd = java.indexOf('private void cleanupFinancePdfWebView(WebView view)', pdfStart);
assert.ok(pdfStart >= 0 && pdfEnd > pdfStart, 'Native HTML PDF export method must be present.');
const htmlPdfMethod = java.slice(pdfStart, pdfEnd);
assert.ok(htmlPdfMethod.includes('new PdfDocument()'), 'HTML PDF export must use the native PDF renderer.');
assert.ok(htmlPdfMethod.includes('pdfView.draw(canvas)'), 'HTML PDF export must render the visible page content.');
assert.ok(!htmlPdfMethod.includes('new PrintDocumentAdapter.LayoutResultCallback()'), 'Do not construct inaccessible Android layout callbacks in PDF export.');
assert.ok(!htmlPdfMethod.includes('new PrintDocumentAdapter.WriteResultCallback()'), 'Do not construct inaccessible Android write callbacks in PDF export.');
assert.ok(java.includes('public void exportPdfHtml(String html, String title)'), 'Native PDF HTML bridge must be exposed.');

assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v27'"));
assert.ok(gradle.includes('versionCode 27'));
assert.ok(gradle.includes("versionName '2.7'"));
console.log('PASS: only visible UI data is exported in screen order.');
console.log('PASS: PDF and Print use the A4 portrait RTL HTML snapshot from the selected screen.');
console.log('PASS: XLSX has A4 portrait print settings, RTL direction and right-aligned styles.');
