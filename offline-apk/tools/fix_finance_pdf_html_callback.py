from pathlib import Path
import re

java_path = (
    Path(__file__).resolve().parents[1]
    / "app" / "src" / "main" / "java" / "com" / "hafz"
    / "offlinefinance" / "MainActivity.java"
)
source = java_path.read_text(encoding="utf-8")

start_match = re.search(
    r"(?m)^[ \t]*private[ \t]+void[ \t]+shareFinancePdfHtml[ \t]*\(",
    source,
)
end_match = re.search(
    r"(?m)^[ \t]*private[ \t]+void[ \t]+cleanupFinancePdfWebView[ \t]*\(",
    source,
)
if not start_match or not end_match or end_match.start() <= start_match.start():
    raise SystemExit(
        "V27 HTML PDF method/cleanup method not found. "
        f"share={bool(start_match)}, cleanup={bool(end_match)}, path={java_path}"
    )

replacement = r'''    private void shareFinancePdfHtml(String html, String title) {
        if (html == null || html.length() > 5 * 1024 * 1024) {
            toast("د PDF لپاره معلومات ډېر لوی دي.");
            return;
        }
        if (rootLayout == null) {
            toast("د PDF پرده په دې وخت کې چمتو نه ده.");
            return;
        }
        runOnUiThread(() -> {
            final int viewWidth = 794;
            final int viewPageHeight = 1123;
            try {
                if (activePdfWebView != null) {
                    if (activePdfWebView.getParent() == rootLayout) {
                        rootLayout.removeView(activePdfWebView);
                    }
                    activePdfWebView.stopLoading();
                    activePdfWebView.destroy();
                    activePdfWebView = null;
                }

                WebView pdfView = new WebView(MainActivity.this);
                activePdfWebView = pdfView;
                pdfView.setBackgroundColor(Color.WHITE);
                pdfView.getSettings().setJavaScriptEnabled(false);
                pdfView.getSettings().setAllowFileAccess(false);
                pdfView.getSettings().setDomStorageEnabled(false);
                pdfView.getSettings().setUseWideViewPort(true);
                pdfView.setVerticalScrollBarEnabled(false);
                pdfView.setHorizontalScrollBarEnabled(false);
                pdfView.setTranslationX(Math.max(1000, rootLayout.getWidth() + 1000));
                rootLayout.addView(
                    pdfView,
                    new android.widget.FrameLayout.LayoutParams(viewWidth, viewPageHeight)
                );

                pdfView.setWebViewClient(new WebViewClient() {
                    private boolean started = false;

                    @Override
                    public void onPageFinished(WebView view, String url) {
                        super.onPageFinished(view, url);
                        if (started) return;
                        started = true;

                        pdfView.post(() -> {
                            PdfDocument document = new PdfDocument();
                            try {
                                pdfView.measure(
                                    View.MeasureSpec.makeMeasureSpec(viewWidth, View.MeasureSpec.EXACTLY),
                                    View.MeasureSpec.makeMeasureSpec(viewPageHeight, View.MeasureSpec.EXACTLY)
                                );
                                pdfView.layout(0, 0, viewWidth, viewPageHeight);

                                int contentHeightPx = Math.max(
                                    viewPageHeight,
                                    (int) Math.ceil(pdfView.getContentHeight() * pdfView.getScale())
                                );
                                int pageCount = Math.max(
                                    1, (contentHeightPx + viewPageHeight - 1) / viewPageHeight
                                );
                                if (pageCount > 200) {
                                    throw new IOException("The report is too long for PDF export.");
                                }

                                final int pdfWidth = 595;
                                final int pdfHeight = 842;
                                for (int pageIndex = 0; pageIndex < pageCount; pageIndex++) {
                                    pdfView.scrollTo(0, pageIndex * viewPageHeight);
                                    PdfDocument.PageInfo pageInfo =
                                        new PdfDocument.PageInfo.Builder(
                                            pdfWidth, pdfHeight, pageIndex + 1
                                        ).create();
                                    PdfDocument.Page page = document.startPage(pageInfo);
                                    android.graphics.Canvas canvas = page.getCanvas();
                                    canvas.save();
                                    canvas.clipRect(0, 0, pdfWidth, pdfHeight);
                                    canvas.scale(
                                        pdfWidth / (float) viewWidth,
                                        pdfHeight / (float) viewPageHeight
                                    );
                                    pdfView.draw(canvas);
                                    canvas.restore();
                                    document.finishPage(page);
                                }

                                ByteArrayOutputStream output = new ByteArrayOutputStream();
                                document.writeTo(output);
                                byte[] bytes = output.toByteArray();
                                if (bytes.length == 0) {
                                    throw new IOException("The generated PDF is empty.");
                                }
                                if (bytes.length > 20 * 1024 * 1024) {
                                    throw new IOException("PDF is too large.");
                                }

                                String fileTitle = title == null || title.trim().isEmpty()
                                    ? "Finance-Report" : title;
                                shareFinanceBytes(
                                    bytes,
                                    safeFinanceFilename(fileTitle, "pdf"),
                                    "application/pdf",
                                    "د مالي مدیریت PDF راپور"
                                );
                            } catch (Exception error) {
                                toast("د PDF جوړول یا شریکول ممکن نه شول: " + error.getMessage());
                            } finally {
                                document.close();
                                cleanupFinancePdfWebView(pdfView, null);
                            }
                        });
                    }
                });

                pdfView.loadDataWithBaseURL(null, html, "text/html", "UTF-8", null);
            } catch (Exception error) {
                toast("د PDF شریکول پیل نه شول: " + error.getMessage());
                if (activePdfWebView != null) {
                    cleanupFinancePdfWebView(activePdfWebView, null);
                }
            }
        });
    }

'''
source = source[:start_match.start()] + replacement + source[end_match.start():]

if "public void exportPdfHtml(String html, String title)" not in source:
    bridge_anchor = '''        @JavascriptInterface
        public void printHtml(String html, String title) {
            printFinanceHtml(html, title);
        }'''
    if source.count(bridge_anchor) != 1:
        raise SystemExit("V27 exportPdfHtml bridge is missing and printHtml anchor was not unique.")
    source = source.replace(
        bridge_anchor,
        '''        @JavascriptInterface
        public void exportPdfHtml(String html, String title) {
            runOnUiThread(() -> shareFinancePdfHtml(html, title));
        }

''' + bridge_anchor,
        1,
    )

verify_start = source.find("private void shareFinancePdfHtml(")
verify_end = source.find("private void cleanupFinancePdfWebView(", verify_start)
if verify_start < 0 or verify_end <= verify_start:
    raise SystemExit("Final HTML PDF method could not be revalidated.")
html_pdf_method = source[verify_start:verify_end]
for bad in (
    "new PrintDocumentAdapter.LayoutResultCallback()",
    "new PrintDocumentAdapter.WriteResultCallback()",
):
    if bad in html_pdf_method:
        raise SystemExit("Inaccessible Android callback constructor remains in HTML PDF method.")
for required in (
    "new PdfDocument()",
    "pdfView.draw(canvas)",
    "PrintDocumentAdapter",
):
    if required == "PrintDocumentAdapter":
        continue
    if required not in html_pdf_method:
        raise SystemExit("A4 HTML PDF rendering feature is missing: " + required)

if source.count("private void shareFinancePdfHtml(") != 1:
    raise SystemExit("Expected exactly one HTML PDF method after patching.")

java_path.write_text(source, encoding="utf-8")
print("PASS: Replaced V27 HTML PDF method with native A4 renderer; no duplicate PDF method or inaccessible callback constructors.")
