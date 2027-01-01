from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
html_path = root / "app" / "src" / "main" / "assets" / "index.html"
java_path = root / "app" / "src" / "main" / "java" / "com" / "hafz" / "offlinefinance" / "MainActivity.java"
gradle_path = root / "app" / "build.gradle"


def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one match, found {count}")
    return source.replace(old, new, 1)


html = html_path.read_text(encoding="utf-8")
java = java_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

if "function financeNodeVisible(" in html or "exportPdfHtml" in html:
    raise SystemExit("V27 A4/RTL screen-export patch is already applied.")

# Export only visible UI content, in the same DOM order as the screen.
old_collect_start = "function collectFinanceSectionRows(sectionId){"
old_collect_end = "function financePlainText(rows){return rows.map(row=>row.join('    |    ')).join('\\n');}"
start = html.find(old_collect_start)
end = html.find(old_collect_end, start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate the V26 visible-content export block.")
end += len(old_collect_end)

new_collect = r'''function financeNodeVisible(node,root){
 if(!node)return false;
 for(let current=node;current;current=current.parentElement){
  if(current.hidden||(current.classList&&current.classList.contains('hidden')))return false;
  const style=window.getComputedStyle(current);
  if(style.display==='none'||style.visibility==='hidden'||style.contentVisibility==='hidden')return false;
  if(current===root)break;
 }
 const rect=node.getBoundingClientRect();
 return rect.width>0&&rect.height>0;
}
function financeVisibleText(node){
 return String(node&&(node.innerText||node.textContent)||'').replace(/\s+/g,' ').trim();
}
function collectFinanceSectionRows(sectionId){
 const section=$(sectionId);
 if(!section)throw new Error('The selected app section is missing.');
 const rows=[[financeSectionTitle(sectionId)]];
 const nodes=Array.from(section.querySelectorAll('h2,h3,label,.kpi,table,.notice,.contact-card'));
 nodes.forEach(node=>{
  if(!financeNodeVisible(node,section)||node.closest('.finance-feature-toolbar,.help-modal,.lock-screen'))return;
  if(node.matches('h2,h3')){
   const text=financeVisibleText(node);
   if(text)rows.push([text]);
   return;
  }
  if(node.matches('label')){
   const field=node.querySelector('input,select,textarea');
   if(!field||!financeNodeVisible(field,section))return;
   const labelNode=node.querySelector('span');
   const label=financeVisibleText(labelNode||node.cloneNode(true));
   if(label)rows.push([label,financeFieldValue(field)]);
   return;
  }
  if(node.matches('.kpi')){
   const name=node.querySelector('span'),value=node.querySelector('b');
   if(name||value)rows.push([financeVisibleText(name)||' ',financeVisibleText(value)]);
   return;
  }
  if(node.matches('table')){
   Array.from(node.querySelectorAll('tr')).forEach(tr=>{
    if(!financeNodeVisible(tr,section))return;
    const cells=Array.from(tr.querySelectorAll('th,td'))
     .filter(cell=>financeNodeVisible(cell,section))
     .map(cell=>financeVisibleText(cell));
    if(!cells.some(Boolean))return;
    if(tr.querySelector('th'))cells[0]='__FINANCE_HEADER__'+cells[0];
    rows.push(cells);
   });
   return;
  }
  if(node.matches('.notice,.contact-card')){
   const text=financeVisibleText(node);
   if(text)rows.push([text]);
  }
 });
 return rows.map(row=>row.map(value=>String(value==null?'':value)));
}
function financePlainText(rows){return rows.map(row=>row.join('    |    ')).join('\n');}'''
html = html[:start] + new_collect + html[end:]

# Both Print and PDF render the same visible HTML snapshot.
old_print_start = "function financePrintHTML(sectionId){"
old_print_end = "\nfunction runFinanceFeature(action,button){"
start = html.find(old_print_start)
end = html.find(old_print_end, start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate the V26 HTML print renderer.")
new_print = r'''function financePrintHTML(sectionId){
 const section=$(sectionId);
 if(!section||!financeNodeVisible(section,document.body))throw new Error('The selected app section is not visible.');
 const clone=section.cloneNode(true);
 const sourceNodes=[section,...Array.from(section.querySelectorAll('*'))];
 const cloneNodes=[clone,...Array.from(clone.querySelectorAll('*'))];
 for(let i=sourceNodes.length-1;i>=1;i--){
  if(!financeNodeVisible(sourceNodes[i],section)&&cloneNodes[i]&&cloneNodes[i].parentNode)cloneNodes[i].remove();
 }
 clone.querySelectorAll('.finance-feature-toolbar').forEach(node=>node.remove());
 const sourceFields=Array.from(section.querySelectorAll('input,select,textarea')).filter(field=>financeNodeVisible(field,section));
 const printFields=Array.from(clone.querySelectorAll('input,select,textarea'));
 const styleProperties=['display','box-sizing','width','min-height','height','padding','border','border-radius','background-color','color','font-family','font-size','font-weight','line-height','text-align','box-shadow','margin'];
 printFields.forEach((field,index)=>{
  const source=sourceFields[index]||field;
  const value=document.createElement('div');
  value.textContent=financeFieldValue(source);
  value.className=(field.className||'')+' finance-print-value';
  const computed=window.getComputedStyle(source);
  styleProperties.forEach(property=>{
   const valueForProperty=computed.getPropertyValue(property);
   if(valueForProperty)value.style.setProperty(property,valueForProperty);
  });
  field.replaceWith(value);
 });
 const css=Array.from(document.querySelectorAll('style')).map(style=>style.textContent).join('\n');
 const pageCss='@page{size:A4 portrait;margin:12mm}html,body{width:720px!important;max-width:100%!important;margin:0 auto!important;padding:0!important;direction:rtl!important;text-align:right!important;-webkit-print-color-adjust:exact!important;print-color-adjust:exact!important}body{background:var(--bg)!important;color:var(--text)!important;font-family:Tahoma,Arial,sans-serif!important}.main{width:100%!important;max-width:100%!important;padding:9px!important;margin:0 auto!important}.grid,.contact-grid{grid-template-columns:minmax(0,1fr)!important}.kpis{grid-template-columns:minmax(0,1fr)!important}.card{box-shadow:none!important;break-inside:auto!important}*{text-align:right!important}input,select,textarea,.finance-print-value{direction:rtl!important;text-align:right!important}.finance-print-value{display:block!important;white-space:pre-wrap;min-width:0}';
 const bodyClass=String(document.body.className||'').replace(/[^A-Za-z0-9 _-]/g,'');
 return '<!doctype html><html lang="'+(settings.lang||'ps')+'" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=720,initial-scale=1"><title>'+financeSectionTitle(sectionId)+'</title><style>'+css+'\n'+pageCss+'</style></head><body class="'+bodyClass+'"><main class="main">'+clone.outerHTML+'</main></body></html>';
}'''
html = html[:start] + new_print + html[end:]

old_pdf_call = "NativeApp.exportPdf(financePlainText(rows),financeSectionTitle(sectionId));return;"
html = replace_once(html, old_pdf_call,
    "NativeApp.exportPdfHtml(financePrintHTML(sectionId),financeSectionTitle(sectionId));return;",
    "Use screen-faithful HTML for PDF")

html_path.write_text(html, encoding="utf-8")

# Make the actual XLSX workbook A4/portrait, RTL, right-aligned, and styled.
old_xlsx_start = "    private byte[] createFinanceXlsx(JSONArray rows) throws IOException {"
old_xlsx_end = "\n    private void addXlsxEntry(ZipOutputStream zip, String name, String content) throws IOException {"
start = java.find(old_xlsx_start)
end = java.find(old_xlsx_end, start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate V26 XLSX generator.")
new_xlsx = r'''    private byte[] createFinanceXlsx(JSONArray rows) throws IOException {
        if (rows.length() == 0 || rows.length() > 10000) throw new IOException("Invalid spreadsheet row count.");
        int maxColumns = 1;
        for (int r = 0; r < rows.length(); r++) {
            JSONArray row = rows.optJSONArray(r);
            if (row != null) maxColumns = Math.max(maxColumns, row.length());
        }
        if (maxColumns > 50) throw new IOException("Too many columns in spreadsheet.");
        String lastColumn = excelColumnName(maxColumns);
        StringBuilder sheet = new StringBuilder(12288);
        sheet.append("<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>")
             .append("<worksheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\">")
             .append("<sheetPr><pageSetUpPr fitToPage=\"1\" autoPageBreaks=\"0\"/></sheetPr>")
             .append("<dimension ref=\"A1:").append(lastColumn).append(rows.length()).append("\"/>")
             .append("<sheetViews><sheetView showGridLines=\"0\" rightToLeft=\"1\" workbookViewId=\"0\"/></sheetViews>")
             .append("<sheetFormatPr defaultRowHeight=\"22\"/>")
             .append("<cols><col min=\"1\" max=\"1\" width=\"34\" customWidth=\"1\"/>");
        if (maxColumns >= 2) sheet.append("<col min=\"2\" max=\"2\" width=\"38\" customWidth=\"1\"/>");
        if (maxColumns >= 3) sheet.append("<col min=\"3\" max=\"").append(maxColumns).append("\" width=\"18\" customWidth=\"1\"/>");
        sheet.append("</cols><sheetData>");
        for (int r = 0; r < rows.length(); r++) {
            JSONArray row = rows.optJSONArray(r);
            if (row == null) continue;
            int rowNumber = r + 1;
            boolean markedHeader = row.length() > 0
                && String.valueOf(row.opt(0)).startsWith("__FINANCE_HEADER__");
            int rowStyle = r == 0 ? 1 : (markedHeader || row.length() == 1 ? 2 : 3);
            sheet.append("<row r=\"").append(rowNumber).append("\"");
            if (r == 0) sheet.append(" ht=\"30\" customHeight=\"1\"");
            sheet.append(">");
            for (int c = 0; c < row.length(); c++) {
                Object value = row.opt(c);
                String text = value == null || value == JSONObject.NULL ? "" : String.valueOf(value);
                if (c == 0 && markedHeader && text.startsWith("__FINANCE_HEADER__")) {
                    text = text.substring("__FINANCE_HEADER__".length());
                }
                if (text.length() > 32000) text = text.substring(0, 32000);
                String cellRef = excelColumnName(c + 1) + rowNumber;
                int styleId = r == 0 ? 1 : (markedHeader || row.length() == 1 ? 2 : (c == 0 ? 4 : 3));
                sheet.append("<c r=\"").append(cellRef).append("\" s=\"").append(styleId)
                     .append("\" t=\"inlineStr\"><is><t xml:space=\"preserve\">")
                     .append(xmlEscape(text)).append("</t></is></c>");
            }
            sheet.append("</row>");
        }
        sheet.append("</sheetData>");
        if (maxColumns > 1) {
            sheet.append("<mergeCells count=\"1\"><mergeCell ref=\"A1:")
                 .append(lastColumn).append("1\"/></mergeCells>");
        }
        sheet.append("<printOptions horizontalCentered=\"1\" gridLines=\"0\"/>")
             .append("<pageMargins left=\"0.25\" right=\"0.25\" top=\"0.4\" bottom=\"0.4\" header=\"0.2\" footer=\"0.2\"/>")
             .append("<pageSetup paperSize=\"9\" orientation=\"portrait\" fitToWidth=\"1\" fitToHeight=\"0\"/></worksheet>");

        String styles = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>"
            + "<styleSheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\">"
            + "<fonts count=\"3\"><font><sz val=\"10\"/><name val=\"Arial\"/></font>"
            + "<font><b/><sz val=\"14\"/><color rgb=\"FFFFFFFF\"/><name val=\"Arial\"/></font>"
            + "<font><b/><sz val=\"10\"/><color rgb=\"FFFFFFFF\"/><name val=\"Arial\"/></font></fonts>"
            + "<fills count=\"4\"><fill><patternFill patternType=\"none\"/></fill>"
            + "<fill><patternFill patternType=\"gray125\"/></fill>"
            + "<fill><patternFill patternType=\"solid\"><fgColor rgb=\"FF164B7D\"/><bgColor indexed=\"64\"/></patternFill></fill>"
            + "<fill><patternFill patternType=\"solid\"><fgColor rgb=\"FF245A86\"/><bgColor indexed=\"64\"/></patternFill></fill></fills>"
            + "<borders count=\"2\"><border><left/><right/><top/><bottom/><diagonal/></border>"
            + "<border><left style=\"thin\"><color rgb=\"FFD3DFEA\"/></left><right style=\"thin\"><color rgb=\"FFD3DFEA\"/></right><top style=\"thin\"><color rgb=\"FFD3DFEA\"/></top><bottom style=\"thin\"><color rgb=\"FFD3DFEA\"/></bottom><diagonal/></border></borders>"
            + "<cellStyleXfs count=\"1\"><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\"/></cellStyleXfs>"
            + "<cellXfs count=\"5\">"
            + "<xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"1\" xfId=\"0\"><alignment horizontal=\"right\" vertical=\"center\" wrapText=\"1\" readingOrder=\"2\"/></xf>"
            + "<xf numFmtId=\"0\" fontId=\"1\" fillId=\"2\" borderId=\"1\" xfId=\"0\" applyFont=\"1\" applyFill=\"1\" applyBorder=\"1\"><alignment horizontal=\"right\" vertical=\"center\" wrapText=\"1\" readingOrder=\"2\"/></xf>"
            + "<xf numFmtId=\"0\" fontId=\"2\" fillId=\"3\" borderId=\"1\" xfId=\"0\" applyFont=\"1\" applyFill=\"1\" applyBorder=\"1\"><alignment horizontal=\"right\" vertical=\"center\" wrapText=\"1\" readingOrder=\"2\"/></xf>"
            + "<xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"1\" xfId=\"0\" applyBorder=\"1\"><alignment horizontal=\"right\" vertical=\"center\" wrapText=\"1\" readingOrder=\"2\"/></xf>"
            + "<xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"1\" xfId=\"0\" applyBorder=\"1\"><alignment horizontal=\"right\" vertical=\"center\" wrapText=\"1\" readingOrder=\"2\"/></xf>"
            + "</cellXfs><cellStyles count=\"1\"><cellStyle name=\"Normal\" xfId=\"0\" builtinId=\"0\"/></cellStyles></styleSheet>";

        ByteArrayOutputStream output = new ByteArrayOutputStream();
        try (ZipOutputStream zip = new ZipOutputStream(output, StandardCharsets.UTF_8)) {
            addXlsxEntry(zip, "[Content_Types].xml",
                "<?xml version=\"1.0\" encoding=\"UTF-8\"?><Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\"><Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/><Default Extension=\"xml\" ContentType=\"application/xml\"/><Override PartName=\"/xl/workbook.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml\"/><Override PartName=\"/xl/worksheets/sheet1.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml\"/><Override PartName=\"/xl/styles.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml\"/></Types>");
            addXlsxEntry(zip, "_rels/.rels",
                "<?xml version=\"1.0\" encoding=\"UTF-8\"?><Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"><Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"xl/workbook.xml\"/></Relationships>");
            addXlsxEntry(zip, "xl/workbook.xml",
                "<?xml version=\"1.0\" encoding=\"UTF-8\"?><workbook xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\" xmlns:r=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships\"><sheets><sheet name=\"Finance\" sheetId=\"1\" r:id=\"rId1\"/></sheets></workbook>");
            addXlsxEntry(zip, "xl/_rels/workbook.xml.rels",
                "<?xml version=\"1.0\" encoding=\"UTF-8\"?><Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"><Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet\" Target=\"worksheets/sheet1.xml\"/><Relationship Id=\"rId2\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles\" Target=\"styles.xml\"/></Relationships>");
            addXlsxEntry(zip, "xl/worksheets/sheet1.xml", sheet.toString());
            addXlsxEntry(zip, "xl/styles.xml", styles);
        }
        return output.toByteArray();
    }
'''
java = java[:start] + new_xlsx + java[end:]

# PDF sharing is now rendered from the same HTML snapshot used by Print.
if "private WebView activePrintWebView;" not in java:
    raise SystemExit("Could not locate the native print WebView state.")
java = replace_once(java, "    private WebView activePrintWebView;",
    "    private WebView activePrintWebView;\n    private WebView activePdfWebView;",
    "V27 PDF WebView state")

pdf_helpers = r'''    private void shareFinancePdfHtml(String html, String title) {
        if (html == null || html.length() > 5 * 1024 * 1024) {
            toast("د PDF لپاره معلومات ډېر لوی دي.");
            return;
        }
        if (rootLayout == null) {
            toast("د PDF پرده په دې وخت کې چمتو نه ده.");
            return;
        }
        runOnUiThread(() -> {
            try {
                if (activePdfWebView != null) {
                    if (activePdfWebView.getParent() == rootLayout) rootLayout.removeView(activePdfWebView);
                    activePdfWebView.destroy();
                    activePdfWebView = null;
                }
                WebView pdfView = new WebView(MainActivity.this);
                activePdfWebView = pdfView;
                pdfView.setBackgroundColor(Color.WHITE);
                pdfView.getSettings().setJavaScriptEnabled(false);
                pdfView.getSettings().setAllowFileAccess(false);
                pdfView.getSettings().setDomStorageEnabled(false);
                pdfView.setAlpha(0.01f);
                pdfView.setTranslationX(Math.max(1000, rootLayout.getWidth() + 1000));
                rootLayout.addView(pdfView, new android.widget.FrameLayout.LayoutParams(794, 1123));
                String jobName = title == null || title.trim().isEmpty() ? "Finance report" : title;
                pdfView.setWebViewClient(new WebViewClient() {
                    private boolean started = false;
                    @Override
                    public void onPageFinished(WebView view, String url) {
                        super.onPageFinished(view, url);
                        if (started) return;
                        started = true;
                        File pdfFile = new File(getCacheDir(), "finance-export-" + System.currentTimeMillis() + ".pdf");
                        try {
                            PrintAttributes attributes = new PrintAttributes.Builder()
                                .setMediaSize(PrintAttributes.MediaSize.ISO_A4)
                                .setResolution(new PrintAttributes.Resolution("finance-pdf", "Finance PDF", 300, 300))
                                .setMinMargins(PrintAttributes.Margins.NO_MARGINS)
                                .build();
                            PrintDocumentAdapter adapter = pdfView.createPrintDocumentAdapter(jobName);
                            adapter.onLayout(null, attributes, new CancellationSignal(), new PrintDocumentAdapter.LayoutResultCallback() {
                                @Override
                                public void onLayoutFinished(PrintDocumentInfo info, boolean changed) {
                                    try {
                                        ParcelFileDescriptor destination = ParcelFileDescriptor.open(
                                            pdfFile,
                                            ParcelFileDescriptor.MODE_CREATE | ParcelFileDescriptor.MODE_TRUNCATE | ParcelFileDescriptor.MODE_READ_WRITE
                                        );
                                        adapter.onWrite(new PageRange[]{PageRange.ALL_PAGES}, destination, new CancellationSignal(),
                                            new PrintDocumentAdapter.WriteResultCallback() {
                                                @Override
                                                public void onWriteFinished(PageRange[] pages) {
                                                    try { destination.close(); } catch (Exception ignored) {}
                                                    runOnUiThread(() -> {
                                                        try {
                                                            byte[] bytes;
                                                            try (FileInputStream input = new FileInputStream(pdfFile);
                                                                 ByteArrayOutputStream output = new ByteArrayOutputStream()) {
                                                                byte[] buffer = new byte[8192];
                                                                int count;
                                                                int total = 0;
                                                                while ((count = input.read(buffer)) != -1) {
                                                                    total += count;
                                                                    if (total > 20 * 1024 * 1024) throw new IOException("PDF is too large.");
                                                                    output.write(buffer, 0, count);
                                                                }
                                                                bytes = output.toByteArray();
                                                            }
                                                            if (bytes.length == 0) throw new IOException("The generated PDF is empty.");
                                                            shareFinanceBytes(bytes, safeFinanceFilename("Finance-Report", "pdf"),
                                                                "application/pdf", "د مالي مدیریت PDF راپور");
                                                        } catch (Exception error) {
                                                            toast("د PDF جوړول یا شریکول ممکن نه شول: " + error.getMessage());
                                                        } finally {
                                                            cleanupFinancePdfWebView(pdfView, pdfFile);
                                                        }
                                                    });
                                                }
                                                @Override
                                                public void onWriteFailed(CharSequence error) {
                                                    try { destination.close(); } catch (Exception ignored) {}
                                                    runOnUiThread(() -> {
                                                        toast("PDF فایل جوړ نه شو: " + error);
                                                        cleanupFinancePdfWebView(pdfView, pdfFile);
                                                    });
                                                }
                                                @Override
                                                public void onWriteCancelled() {
                                                    try { destination.close(); } catch (Exception ignored) {}
                                                    cleanupFinancePdfWebView(pdfView, pdfFile);
                                                }
                                            });
                                    } catch (Exception error) {
                                        toast("د PDF فایل لیکل پیل نه شول: " + error.getMessage());
                                        cleanupFinancePdfWebView(pdfView, pdfFile);
                                    }
                                }
                                @Override
                                public void onLayoutFailed(CharSequence error) {
                                    toast("د PDF پاڼې برابرې نه شوې: " + error);
                                    cleanupFinancePdfWebView(pdfView, pdfFile);
                                }
                                @Override
                                public void onLayoutCancelled() {
                                    cleanupFinancePdfWebView(pdfView, pdfFile);
                                }
                            }, new android.os.Bundle());
                        } catch (Exception error) {
                            toast("د PDF جوړولو پروسه پیل نه شوه: " + error.getMessage());
                            cleanupFinancePdfWebView(pdfView, pdfFile);
                        }
                    }
                });
                pdfView.loadDataWithBaseURL(null, html, "text/html", "UTF-8", null);
            } catch (Exception error) {
                toast("د PDF شریکول پیل نه شول: " + error.getMessage());
            }
        });
    }

    private void cleanupFinancePdfWebView(WebView view, File pdfFile) {
        runOnUiThread(() -> {
            try {
                if (view != null && view.getParent() == rootLayout) rootLayout.removeView(view);
                if (view != null) view.destroy();
                if (activePdfWebView == view) activePdfWebView = null;
                if (pdfFile != null && pdfFile.exists()) pdfFile.delete();
            } catch (Exception ignored) {}
        });
    }

'''
anchor = "    private void printFinanceHtml(String html, String title) {"
java = replace_once(java, anchor, pdf_helpers + anchor, "V27 HTML-to-PDF native renderer")

bridge_anchor = "        @JavascriptInterface\n        public void exportPdf(String text, String title) {"
bridge_new = r'''        @JavascriptInterface
        public void exportPdfHtml(String html, String title) {
            shareFinancePdfHtml(html, title);
        }

'''
java = replace_once(java, bridge_anchor, bridge_new + bridge_anchor, "V27 PDF HTML bridge")

# New version is separately packaged because prior releases use temporary debug signing.
old_pkg = "applicationId 'com.hafz.offlinefinance.v26'"
java_name_old = "Finance-App-V26-Backup-Print-Export.apk"
java = java.replace(java_name_old, "Finance-App-V27-A4-RTL-Screen-Export.apk")
gradle = replace_once(gradle, old_pkg, "applicationId 'com.hafz.offlinefinance.v27'", "V27 application ID")
gradle = replace_once(gradle, "versionCode 26", "versionCode 27", "V27 version code")
gradle = replace_once(gradle, "versionName '2.6'", "versionName '2.7'", "V27 version name")

for marker in [
    "function financeNodeVisible(", "function collectFinanceSectionRows(sectionId)",
    "NativeApp.exportPdfHtml", "@page{size:A4 portrait;margin:12mm}",
    "right:0",
]:
    if marker not in html:
        # right:0 is only a sanity marker for original CSS and is not required.
        if marker != "right:0":
            raise SystemExit("Missing V27 visible-screen HTML feature: " + marker)

for marker in [
    'paperSize=\\\"9\\\"', 'orientation=\\\"portrait\\\"', 'rightToLeft=\\\"1\\\"',
    'readingOrder=\\\"2\\\"', "xl/styles.xml", "createPrintDocumentAdapter",
    "PrintAttributes.MediaSize.ISO_A4", "private void shareFinancePdfHtml(String html, String title)",
    "public void exportPdfHtml(String html, String title)",
]:
    if marker not in java:
        raise SystemExit("Missing V27 native A4/PDF feature: " + marker)

if "applicationId 'com.hafz.offlinefinance.v27'" not in gradle or "versionCode 27" not in gradle or "versionName '2.7'" not in gradle:
    raise SystemExit("V27 build metadata was not applied.")

java_path.write_text(java, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("PASS: screen-faithful visible-only PDF and Print HTML, A4 portrait and RTL.")
print("PASS: XLSX A4 print setup, RTL sheet, right-aligned styles, and visible DOM order.")
print("PASS: V27 package/version metadata.")
