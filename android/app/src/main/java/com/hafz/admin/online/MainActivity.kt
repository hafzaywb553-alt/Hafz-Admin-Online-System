package com.hafz.admin.online

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.util.Base64
import android.view.Gravity
import android.view.View
import android.view.WindowManager
import android.webkit.ConsoleMessage
import android.webkit.PermissionRequest
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import android.widget.ProgressBar
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.content.ContextCompat

class MainActivity : ComponentActivity() {
    companion object {
        private const val APP_URL = "https://hafz-admin-online-system.web.app/"
        private const val APP_HOST = "hafz-admin-online-system.web.app"
        private const val MAX_DOWNLOAD_BYTES = 20 * 1024 * 1024
    }

    private lateinit var webView: WebView
    private lateinit var progressBar: ProgressBar
    private var filePathCallback: ValueCallback<Array<Uri>>? = null
    private var pendingWebPermission: PermissionRequest? = null
    private var pendingWebResources: Array<String> = emptyArray()
    private var pendingSaveBytes: ByteArray? = null
    private var pendingSaveMime: String = "application/octet-stream"

    private val filePicker = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { result ->
        val callback = filePathCallback
        filePathCallback = null
        val uris = if (result.resultCode == Activity.RESULT_OK) {
            WebChromeClient.FileChooserParams.parseResult(result.resultCode, result.data)
        } else null
        callback?.onReceiveValue(uris)
    }

    private val saveFilePicker = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { result ->
        val bytes = pendingSaveBytes
        pendingSaveBytes = null
        if (result.resultCode != Activity.RESULT_OK || result.data?.data == null || bytes == null) {
            toast("فایل خوندي نه شو.")
            return@registerForActivityResult
        }
        try {
            contentResolver.openOutputStream(result.data!!.data!!, "w")?.use { output ->
                output.write(bytes)
                output.flush()
            } ?: throw IllegalStateException("Cannot open destination stream")
            toast("فایل د موبایل په ټاکل شوي ځای کې خوندي شو.")
        } catch (error: Exception) {
            toast("فایل خوندي نه شو: ${error.localizedMessage ?: "ناڅرګنده ستونزه"}")
        }
    }

    private val mediaPermissionPicker = registerForActivityResult(
        ActivityResultContracts.RequestMultiplePermissions()
    ) { grants ->
        val request = pendingWebPermission
        val resources = pendingWebResources
        pendingWebPermission = null
        pendingWebResources = emptyArray()
        if (request == null) return@registerForActivityResult

        val approved = resources.all { resource ->
            when (resource) {
                PermissionRequest.RESOURCE_VIDEO_CAPTURE ->
                    grants[Manifest.permission.CAMERA] == true ||
                        ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED
                PermissionRequest.RESOURCE_AUDIO_CAPTURE ->
                    grants[Manifest.permission.RECORD_AUDIO] == true ||
                        ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
                else -> false
            }
        }
        runCatching {
            if (approved) request.grant(resources) else request.deny()
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE)
        window.statusBarColor = Color.rgb(5, 22, 26)
        window.navigationBarColor = Color.rgb(5, 22, 26)

        val root = FrameLayout(this)
        webView = WebView(this)
        progressBar = ProgressBar(this, null, android.R.attr.progressBarStyleHorizontal).apply {
            isIndeterminate = false
            max = 100
            progress = 0
        }

        root.addView(
            webView,
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT
            )
        )
        root.addView(
            progressBar,
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                dp(3),
                Gravity.TOP
            )
        )
        setContentView(root)

        with(webView.settings) {
            javaScriptEnabled = true
            domStorageEnabled = true
            databaseEnabled = true
            allowFileAccess = false
            allowContentAccess = true
            javaScriptCanOpenWindowsAutomatically = false
            setSupportMultipleWindows(false)
            mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
            cacheMode = WebSettings.LOAD_DEFAULT
            textZoom = 100
            mediaPlaybackRequiresUserGesture = true
            setGeolocationEnabled(false)
            userAgentString = "$userAgentString HafzAdminAndroid/1.0"
        }

        webView.setBackgroundColor(Color.rgb(2, 12, 17))
        webView.isFocusable = true
        webView.isFocusableInTouchMode = true
        webView.overScrollMode = View.OVER_SCROLL_NEVER

        android.webkit.CookieManager.getInstance().apply {
            setAcceptCookie(true)
            setAcceptThirdPartyCookies(webView, true)
        }

        webView.addJavascriptInterface(AndroidDownloadBridge(), "AndroidDownloadBridge")
        webView.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest): Boolean {
                val uri = request.url
                if (uri.scheme == "https" && uri.host == APP_HOST) return false
                if (uri.scheme == "about") return false
                if (uri.scheme in listOf("https", "http", "tel", "mailto", "sms", "geo")) {
                    runCatching { startActivity(Intent(Intent.ACTION_VIEW, uri)) }
                    return true
                }
                return true
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                progressBar.visibility = View.GONE
                super.onPageFinished(view, url)
            }

            override fun onReceivedError(
                view: WebView?,
                request: WebResourceRequest?,
                error: WebResourceError?
            ) {
                super.onReceivedError(view, request, error)
                if (request?.isForMainFrame == true) showOfflinePage()
            }
        }

        webView.webChromeClient = object : WebChromeClient() {
            override fun onProgressChanged(view: WebView?, newProgress: Int) {
                progressBar.progress = newProgress
                progressBar.visibility = if (newProgress >= 100) View.GONE else View.VISIBLE
                super.onProgressChanged(view, newProgress)
            }

            override fun onShowFileChooser(
                webView: WebView?,
                filePathCallback: ValueCallback<Array<Uri>>?,
                fileChooserParams: FileChooserParams?
            ): Boolean {
                this@MainActivity.filePathCallback?.onReceiveValue(null)
                this@MainActivity.filePathCallback = filePathCallback
                return try {
                    val intent = fileChooserParams?.createIntent()
                        ?: Intent(Intent.ACTION_OPEN_DOCUMENT).apply {
                            addCategory(Intent.CATEGORY_OPENABLE)
                            type = "*/*"
                        }
                    filePicker.launch(intent)
                    true
                } catch (error: Exception) {
                    this@MainActivity.filePathCallback?.onReceiveValue(null)
                    this@MainActivity.filePathCallback = null
                    toast("د فایل ټاکلو کړکۍ پرانیستل نه شوه.")
                    false
                }
            }

            override fun onPermissionRequest(request: PermissionRequest?) {
                if (request == null) return
                runOnUiThread {
                    val supported = request.resources.filter {
                        it == PermissionRequest.RESOURCE_VIDEO_CAPTURE ||
                            it == PermissionRequest.RESOURCE_AUDIO_CAPTURE
                    }.toTypedArray()
                    if (supported.isEmpty()) {
                        request.deny()
                        return@runOnUiThread
                    }
                    val needed = mutableListOf<String>()
                    if (supported.contains(PermissionRequest.RESOURCE_VIDEO_CAPTURE) &&
                        ContextCompat.checkSelfPermission(this@MainActivity, Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED
                    ) needed.add(Manifest.permission.CAMERA)
                    if (supported.contains(PermissionRequest.RESOURCE_AUDIO_CAPTURE) &&
                        ContextCompat.checkSelfPermission(this@MainActivity, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED
                    ) needed.add(Manifest.permission.RECORD_AUDIO)

                    if (needed.isEmpty()) {
                        request.grant(supported)
                    } else {
                        pendingWebPermission = request
                        pendingWebResources = supported
                        mediaPermissionPicker.launch(needed.toTypedArray())
                    }
                }
            }

            override fun onConsoleMessage(message: ConsoleMessage): Boolean {
                android.util.Log.d("HafzWebView", "${message.message()} (${message.lineNumber()})")
                return true
            }
        }

        webView.setDownloadListener { url, _, contentDisposition, mimeType, _ ->
            runCatching {
                val uri = Uri.parse(url)
                if (uri.scheme == "https" || uri.scheme == "http") {
                    startActivity(Intent(Intent.ACTION_VIEW, uri))
                } else {
                    toast("دا ډول ډاونلوډ د Android د فایل خوندي کولو له لارې ترسره کړئ.")
                }
            }.onFailure { toast("د ډاونلوډ لینک پرانیستل نه شو.") }
        }

        webView.loadUrl(APP_URL)

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (::webView.isInitialized && webView.canGoBack()) {
                    webView.goBack()
                } else {
                    finish()
                }
            }
        })
    }

    private inner class AndroidDownloadBridge {
        @android.webkit.JavascriptInterface
        fun saveFile(base64Data: String, fileName: String, mimeType: String) {
            if (base64Data.length > 30_000_000) {
                runOnUiThread { toast("فایل د خوندي کولو له ټاکلي حد څخه لوی دی.") }
                return
            }
            val bytes = try {
                Base64.decode(base64Data, Base64.DEFAULT)
            } catch (_: IllegalArgumentException) {
                runOnUiThread { toast("د فایل معلومات سم نه دي.") }
                return
            }
            if (bytes.isEmpty() || bytes.size > MAX_DOWNLOAD_BYTES) {
                runOnUiThread { toast("د فایل اندازه باید تر ۲۰ MB کمه وي.") }
                return
            }
            runOnUiThread {
                pendingSaveBytes = bytes
                pendingSaveMime = mimeType.take(120).ifBlank { "application/octet-stream" }
                val safeName = fileName.replace(Regex("[\\\\/:*?\"<>|]"), "_").take(120).ifBlank { "download" }
                val intent = Intent(Intent.ACTION_CREATE_DOCUMENT).apply {
                    addCategory(Intent.CATEGORY_OPENABLE)
                    type = pendingSaveMime
                    putExtra(Intent.EXTRA_TITLE, safeName)
                }
                saveFilePicker.launch(intent)
            }
        }
    }

    private fun showOfflinePage() {
        val html = """
            <!doctype html><html lang="ps" dir="rtl"><meta charset="utf-8">
            <meta name="viewport" content="width=device-width,initial-scale=1">
            <title>اتصال نشته</title>
            <body style="margin:0;background:#061713;color:#eef9f2;font:18px Tahoma,Arial;text-align:center;padding:15vh 22px">
              <h2>له انټرنېټ سره اتصال نشته</h2>
              <p>Hafz Admin Online System آنلاین Firebase اتصال ته اړتیا لري. خپل انټرنېټ وګورئ او بیا هڅه وکړئ.</p>
              <button onclick="location.href='$APP_URL'" style="padding:14px 24px;border:0;border-radius:12px;background:#31cf88;color:#062014;font-size:17px;font-weight:bold">بیا هڅه وکړئ</button>
            </body></html>
        """.trimIndent()
        webView.loadDataWithBaseURL(APP_URL, html, "text/html", "UTF-8", null)
    }

    private fun dp(value: Int): Int = (value * resources.displayMetrics.density).toInt()
    private fun toast(message: String) = Toast.makeText(this, message, Toast.LENGTH_LONG).show()

    override fun onDestroy() {
        if (::webView.isInitialized) {
            webView.stopLoading()
            webView.removeJavascriptInterface("AndroidDownloadBridge")
            webView.destroy()
        }
        super.onDestroy()
    }
}
