from pathlib import Path

java_path = (
    Path(__file__).resolve().parents[1]
    / "app" / "src" / "main" / "java" / "com" / "hafz"
    / "offlinefinance" / "MainActivity.java"
)
source = java_path.read_text(encoding="utf-8")

field_anchor = "    private WebView activePrintWebView;"
if source.count(field_anchor) != 1:
    raise SystemExit("Could not locate the existing print WebView field.")
if "private WebView activePdfWebView;" not in source:
    source = source.replace(
        field_anchor,
        field_anchor + "\n    private WebView activePdfWebView;",
        1,
    )

pdf_method_anchor = "    private void shareFinancePdf(String text, String title) {"
if source.count(pdf_method_anchor) != 1:
    raise SystemExit("Could not locate the existing text-based PDF method.")
if "private void shareFinancePdfHtml(String html, String title)" not in source:
    pdf_method = r'''    private void shareFinancePdfHtml(String html, String title) {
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
                                cleanupFinancePdfWebView(pdfView);
                            }
                        });
                    }
                });

                pdfView.loadDataWithBaseURL(null, html, "text/html", "UTF-8", null);
            } catch (Exception error) {
                toast("د PDF شریکول پیل نه شول: " + error.getMessage());
                if (activePdfWebView != null) {
                    cleanupFinancePdfWebView(activePdfWebView);
                }
            }
        });
    }

    private void cleanupFinancePdfWebView(WebView view) {
        runOnUiThread(() -> {
            try {
                if (view != null && rootLayout != null && view.getParent() == rootLayout) {
                    rootLayout.removeView(view);
                }
                if (view != null) {
                    view.stopLoading();
                    view.destroy();
                }
                if (activePdfWebView == view) activePdfWebView = null;
            } catch (Exception ignored) {}
        });
    }

'''
    source = source.replace(pdf_method_anchor, pdf_method + pdf_method_anchor, 1)

bridge_anchor = '''        @JavascriptInterface
        public void printHtml(String html, String title) {
            printFinanceHtml(html, title);
        }'''
if source.count(bridge_anchor) != 1:
    raise SystemExit("Could not locate the existing printHtml JavaScript bridge.")
bridge_method = '''        @JavascriptInterface
        public void exportPdfHtml(String html, String title) {
            runOnUiThread(() -> shareFinancePdfHtml(html, title));
        }

'''
if "public void exportPdfHtml(String html, String title)" not in source:
    source = source.replace(bridge_anchor, bridge_method + bridge_anchor, 1)

if "new PrintDocumentAdapter.LayoutResultCallback()" in source:
    raise SystemExit("Illegal LayoutResultCallback constructor remains.")
if "new PrintDocumentAdapter.WriteResultCallback()" in source:
    raise SystemExit("Illegal WriteResultCallback constructor remains.")
for required in (
    "private void shareFinancePdfHtml(String html, String title)",
    "private void cleanupFinancePdfWebView(WebView view)",
    "public void exportPdfHtml(String html, String title)",
    "new PdfDocument()",
    "pdfView.draw(canvas)",
):
    if required not in source:
        raise SystemExit("Native HTML PDF implementation is incomplete: " + required)

java_path.write_text(source, encoding="utf-8")
print("PASS: Added visible-screen HTML PDF sharing with native A4 PdfDocument pages and retained Android print.")
