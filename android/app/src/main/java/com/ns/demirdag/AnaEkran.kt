package com.ns.demirdag

import android.annotation.SuppressLint
import android.app.Activity
import android.app.AlertDialog
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Intent
import android.content.SharedPreferences
import android.content.pm.ActivityInfo
import android.content.res.AssetManager
import android.graphics.Color
import android.graphics.Rect
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.SystemClock
import android.util.Log
import android.view.View
import android.view.ViewGroup.LayoutParams.MATCH_PARENT
import android.view.WindowInsets
import android.view.WindowInsetsController
import android.view.WindowManager
import android.webkit.ConsoleMessage
import android.webkit.JavascriptInterface
import android.webkit.RenderProcessGoneDetail
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import android.widget.Toast
import android.window.OnBackInvokedDispatcher
import org.json.JSONObject
import java.io.ByteArrayInputStream
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import kotlin.concurrent.thread

/**
 * NS Demirdağ'ın tek ekranı. Oyun APK'nın içindeki web dosyalarıdır (assets/oyun);
 * burası onları tam ekran bir WebView'de açar, kaydı telefona yazar, geri tuşunu ve ekran kenarını oyuna bildirir.
 */
class AnaEkran : Activity() {
    private lateinit var kok: FrameLayout
    private lateinit var kayit: SharedPreferences
    private lateinit var pano: ClipboardManager
    private var web: WebView? = null

    @Volatile private var kenar = "0,0,0,0"
    @Volatile private var yeniSurum = ""
    private var klavye = 0f
    private var sonGeri = 0L
    private var sonCokme = 0L

    override fun onCreate(durum: Bundle?) {
        super.onCreate(durum)
        kayit = getSharedPreferences("kayit", MODE_PRIVATE)
        pano = getSystemService(CLIPBOARD_SERVICE) as ClipboardManager
        yonUygula(yonOku())
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        if (Build.VERSION.SDK_INT >= 28) window.attributes = window.attributes.apply {
            layoutInDisplayCutoutMode =
                if (Build.VERSION.SDK_INT >= 30) WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS
                else WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
        }
        kok = FrameLayout(this).apply { setBackgroundColor(ZEMIN) }
        setContentView(kok)
        kok.setOnApplyWindowInsetsListener { _, i -> kenarOlc(i); bosKenar(i) }
        // sol kenardan başlayan yürütme parmağı "geri" sayılmasın
        if (Build.VERSION.SDK_INT >= 29) kok.addOnLayoutChangeListener { v, sol, ust, sag, alt, _, _, _, _ ->
            v.systemGestureExclusionRects = listOf(Rect(0, 0, sag - sol, alt - ust))
        }
        tamEkran()
        if (Build.VERSION.SDK_INT >= 33)
            onBackInvokedDispatcher.registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT) { geri() }
        surumBak()
        webDenetle()
    }

    /* ---------- Ekran ---------- */

    @Suppress("DEPRECATION")
    private fun tamEkran() {
        if (Build.VERSION.SDK_INT >= 30) {
            window.setDecorFitsSystemWindows(false)
            window.insetsController?.run {
                systemBarsBehavior = WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
                hide(WindowInsets.Type.systemBars())
            }
        } else window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or
            View.SYSTEM_UI_FLAG_FULLSCREEN or View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_LAYOUT_STABLE or
            View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
    }

    override fun onWindowFocusChanged(odak: Boolean) {
        super.onWindowFocusChanged(odak)
        if (odak) tamEkran()
    }

    /** Kamera deliği ve klavye: ölçüleri CSS pikseline çevirip oyuna verir. */
    private fun kenarOlc(i: WindowInsets) {
        val d = resources.displayMetrics.density
        var s = "0,0,0,0"
        if (Build.VERSION.SDK_INT >= 28) i.displayCutout?.let {
            s = listOf(it.safeInsetLeft, it.safeInsetTop, it.safeInsetRight, it.safeInsetBottom).joinToString(",") { p -> (p / d).toString() }
        }
        val k = if (Build.VERSION.SDK_INT >= 30) i.getInsets(WindowInsets.Type.ime()).bottom / d else 0f
        if (klavye > 0 && k == 0f) kok.post { tamEkran() }
        if (s != kenar || k != klavye) { kenar = s; klavye = k; js("window.nsKenar&&nsKenar($s,$k)") }
    }

    @Suppress("DEPRECATION")
    private fun bosKenar(i: WindowInsets): WindowInsets =
        if (Build.VERSION.SDK_INT >= 30) WindowInsets.CONSUMED else i.consumeSystemWindowInsets()

    private fun yonOku(): String = kayit.getString(YON, null) ?: "yatay"

    @SuppressLint("SourceLockedOrientationActivity")
    private fun yonUygula(y: String) {
        requestedOrientation = when (y) {
            "dikey" -> ActivityInfo.SCREEN_ORIENTATION_USER_PORTRAIT
            "oto" -> ActivityInfo.SCREEN_ORIENTATION_FULL_USER
            else -> ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
        }
    }

    /* ---------- WebView ---------- */

    private fun webDenetle() {
        val p = try { WebView.getCurrentWebViewPackage() } catch (e: Exception) { null }
        val s = p?.versionName?.substringBefore('.')?.toIntOrNull()
        if (s != null && s < EN_AZ_WEBVIEW) sor(getString(R.string.web_eski, p.versionName), R.string.yine_ac) { webKur() } else webKur()
    }

    private fun sor(yazi: String, tamam: Int, is_: () -> Unit) {
        AlertDialog.Builder(this).setMessage(yazi).setCancelable(false)
            .setPositiveButton(R.string.guncelle) { _, _ -> ac("https://play.google.com/store/apps/details?id=com.google.android.webview"); finish() }
            .setNegativeButton(tamam) { _, _ -> is_() }.show()
    }

    @SuppressLint("SetJavaScriptEnabled")
    private fun webKur() {
        val w = try { WebView(this) } catch (e: Exception) { Log.e(IZ, "WebView yok", e); sor(getString(R.string.web_yok), R.string.kapat) { finish() }; return }
        web = w
        w.setBackgroundColor(ZEMIN)
        w.isHapticFeedbackEnabled = false
        w.overScrollMode = View.OVER_SCROLL_NEVER
        w.isVerticalScrollBarEnabled = false
        w.isHorizontalScrollBarEnabled = false
        w.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            mediaPlaybackRequiresUserGesture = false
            allowFileAccess = false
            allowContentAccess = false
            useWideViewPort = true
            loadWithOverviewMode = true
            textZoom = 100 // telefonun yazı boyutu ayarı düğmeleri taşırmasın
            setSupportZoom(false)
        }
        w.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, true)
        w.addJavascriptInterface(Kabuk(), "NSKabuk")
        w.webViewClient = Dosyalar()
        w.webChromeClient = object : WebChromeClient() {
            override fun onConsoleMessage(m: ConsoleMessage): Boolean { Log.d(IZ, "${m.message()} (${m.sourceId()}:${m.lineNumber()})"); return true }
        }
        kok.addView(w, FrameLayout.LayoutParams(MATCH_PARENT, MATCH_PARENT))
        w.requestFocus()
        w.loadUrl("https://$EV/index.html")
    }

    private fun js(s: String) { web?.evaluateJavascript(s, null) }

    /** Oyunun istediği her dosya APK'dan verilir, sayfa internete hiç çıkmaz. */
    private inner class Dosyalar : WebViewClient() {
        override fun shouldInterceptRequest(v: WebView, r: WebResourceRequest): WebResourceResponse {
            val yol = r.url.path.orEmpty().trimStart('/').ifEmpty { "index.html" }
            if (r.url.host == EV) try {
                val t = TUR[yol.substringAfterLast('.')] ?: "application/octet-stream"
                val a = assets.open("oyun/$yol", AssetManager.ACCESS_STREAMING)
                return WebResourceResponse(t, if (t.startsWith("text/") || t.endsWith("json")) "utf-8" else null, 200, "OK", BASLIK, a)
            } catch (e: IOException) { Log.w(IZ, "dosya yok: $yol") }
            return WebResourceResponse("text/plain", "utf-8", 404, "Yok", emptyMap(), ByteArrayInputStream(ByteArray(0)))
        }

        override fun shouldOverrideUrlLoading(v: WebView, r: WebResourceRequest): Boolean = r.url.host != EV

        override fun onPageFinished(v: WebView, url: String) { js("window.nsKenar&&nsKenar($kenar,$klavye)") }

        // bellek bitip oyun kapanırsa baştan aç, kayıt telefonda duruyor
        override fun onRenderProcessGone(v: WebView, d: RenderProcessGoneDetail): Boolean {
            Log.e(IZ, "görüntü süreci kapandı, çökme=${d.didCrash()}")
            kok.removeView(v); v.destroy(); if (web === v) web = null
            val simdi = SystemClock.elapsedRealtime(); val ust = simdi - sonCokme < 60_000; sonCokme = simdi
            if (isFinishing || isDestroyed) return true
            if (ust) AlertDialog.Builder(this@AnaEkran).setMessage(R.string.web_coktu).setCancelable(false)
                .setPositiveButton(R.string.tekrar) { _, _ -> webKur() }.setNegativeButton(R.string.kapat) { _, _ -> finish() }.show()
            else webKur()
            return true
        }
    }

    /* ---------- Oyunun JavaScript tarafından çağırdıkları (dag/kabuk.js, dag/core.js) ---------- */

    @Suppress("unused")
    private inner class Kabuk {
        // SharedPreferences: yazılan hemen okunur, ekran kapanırken diske inmesi garanti
        @JavascriptInterface fun oku(k: String): String? = kayit.getString(ON + k, null)
        @JavascriptInterface fun yaz(k: String, v: String) { kayit.edit().putString(ON + k, v).apply() }
        @JavascriptInterface fun sil(k: String) { kayit.edit().remove(ON + k).apply() }

        @JavascriptInterface fun pano(): String = try { this@AnaEkran.pano.primaryClip?.getItemAt(0)?.coerceToText(this@AnaEkran)?.toString().orEmpty() } catch (e: Exception) { "" }
        @JavascriptInterface fun panoya(s: String) { this@AnaEkran.pano.setPrimaryClip(ClipData.newPlainText("NS Demirdağ", s)) }

        @JavascriptInterface fun kenar(): String = this@AnaEkran.kenar
        @JavascriptInterface fun yonOku(): String = this@AnaEkran.yonOku()
        @JavascriptInterface fun yon(y: String) { kayit.edit().putString(YON, y).apply(); runOnUiThread { yonUygula(y) } }

        /** Kare sınırı 30 ya da 60 ise ekran da 60'a iner, telefon az ısınır. 0: ekran ne veriyorsa. */
        @JavascriptInterface fun hz(n: Int) { runOnUiThread { window.attributes = window.attributes.apply { preferredRefreshRate = if (n in 1..60) 60f else 0f } } }

        @JavascriptInterface fun surum(): String = BuildConfig.VERSION_NAME
        @JavascriptInterface fun yeni(): String = yeniSurum
        @JavascriptInterface fun indir() { runOnUiThread { ac("https://github.com/${BuildConfig.DEPO}/releases/latest/download/NS-Demirdag.apk") } }
        @JavascriptInterface fun cik() { runOnUiThread { finishAndRemoveTask() } }
    }

    private fun ac(adres: String) {
        try { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(adres)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } catch (e: Exception) { Log.w(IZ, "açılamadı: $adres", e) }
    }

    /** GitHub'da daha yeni bir sürüm varsa başlıkta düğme çıkar. Depo gizliyse ya da internet yoksa sessizce geçer. */
    private fun surumBak() {
        thread(isDaemon = true) {
            try {
                val c = URL("https://api.github.com/repos/${BuildConfig.DEPO}/releases/latest").openConnection() as HttpURLConnection
                c.connectTimeout = 5000; c.readTimeout = 5000
                c.setRequestProperty("Accept", "application/vnd.github+json")
                if (c.responseCode == 200) {
                    val s = JSONObject(c.inputStream.bufferedReader().use { it.readText() }).getString("tag_name").removePrefix("v")
                    if (dahaYeni(s, BuildConfig.VERSION_NAME)) yeniSurum = s
                }
                c.disconnect()
            } catch (e: Exception) { Log.d(IZ, "sürüm bakılamadı: ${e.message}") }
        }
    }

    /* ---------- Geri tuşu ve yaşam döngüsü ---------- */

    /** Önce oyun içinde bir pencere kapanır ya da oyun durur; başlıktaysa ikinci basışta çıkar. */
    private fun geri() {
        val w = web ?: return finish()
        w.evaluateJavascript("window.nsGeri?nsGeri():0") { s ->
            if (s == "1") return@evaluateJavascript
            val simdi = SystemClock.elapsedRealtime()
            if (simdi - sonGeri < 2200) finishAndRemoveTask() else { sonGeri = simdi; Toast.makeText(this, R.string.cik_sor, Toast.LENGTH_SHORT).show() }
        }
    }

    @Deprecated("Android 13 öncesi için") @Suppress("DEPRECATION") @SuppressLint("GestureBackNavigation", "MissingSuperCall")
    override fun onBackPressed() { geri() }

    override fun onPause() { js("window.nsDur&&nsDur(1)"); web?.onPause(); super.onPause() }

    override fun onResume() { super.onResume(); web?.onResume(); js("window.nsDur&&nsDur(0)"); tamEkran() }

    override fun onDestroy() { web?.let { kok.removeView(it); it.destroy() }; web = null; super.onDestroy() }

    companion object {
        private const val IZ = "NSDemirdag"
        private const val EV = "appassets.androidplatform.net" // Google'ın bu iş için ayırdığı, gerçekte var olmayan adres
        private const val ON = "o:"
        private const val YON = "yon"
        private const val EN_AZ_WEBVIEW = 104
        private val ZEMIN = Color.rgb(13, 11, 10)
        private val BASLIK = mapOf("Cache-Control" to "no-cache", "Access-Control-Allow-Origin" to "*")
        private val TUR = mapOf(
            "html" to "text/html", "js" to "text/javascript", "css" to "text/css", "json" to "application/json",
            "jpg" to "image/jpeg", "png" to "image/png", "webp" to "image/webp", "mp3" to "audio/mpeg", "woff2" to "font/woff2",
        )

        /** "1.10" > "1.9" */
        fun dahaYeni(a: String, b: String): Boolean {
            val x = a.split('.').map { it.toIntOrNull() ?: 0 }; val y = b.split('.').map { it.toIntOrNull() ?: 0 }
            for (i in 0 until maxOf(x.size, y.size)) { val p = x.getOrElse(i) { 0 }; val q = y.getOrElse(i) { 0 }; if (p != q) return p > q }
            return false
        }
    }
}
