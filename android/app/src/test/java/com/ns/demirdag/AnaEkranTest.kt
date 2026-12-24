package com.ns.demirdag

import android.content.pm.ActivityInfo
import android.net.Uri
import android.os.Looper
import android.view.View
import android.view.ViewGroup
import android.webkit.WebResourceRequest
import android.webkit.WebView
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config

/** Kabuk açılıyor mu, dosyaları veriyor mu, kayıt ve geri tuşu çalışıyor mu. */
@RunWith(RobolectricTestRunner::class)
class AnaEkranTest {
    private val ev = "https://appassets.androidplatform.net"

    private fun webBul(v: View): WebView? {
        if (v is WebView) return v
        if (v is ViewGroup) for (i in 0 until v.childCount) webBul(v.getChildAt(i))?.let { return it }
        return null
    }

    private fun istek(adres: String) = object : WebResourceRequest {
        override fun getUrl(): Uri = Uri.parse(adres)
        override fun isForMainFrame() = false
        override fun isRedirect() = false
        override fun hasGesture() = false
        override fun getMethod() = "GET"
        override fun getRequestHeaders() = emptyMap<String, String>()
    }

    private fun Any.cagir(ad: String, vararg p: Any): Any? {
        val t = p.map { if (it is Int) Int::class.javaPrimitiveType!! else it.javaClass }.toTypedArray()
        return javaClass.getDeclaredMethod(ad, *t).apply { isAccessible = true }.invoke(this, *p)
    }

    @Test @Config(sdk = [26, 28, 29, 30, 31, 33, 34, 35, 36])
    fun acilirKapanir() {
        val c = Robolectric.buildActivity(AnaEkran::class.java).setup()
        val a = c.get(); val web = webBul(a.window.decorView)!!; val s = shadowOf(web)
        assertEquals("$ev/index.html", s.lastLoadedUrl)
        assertEquals(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE, a.requestedOrientation)

        // dosyalar APK'dan geliyor, dışarısı kapalı
        val w = s.webViewClient
        val r = w.shouldInterceptRequest(web, istek("$ev/index.html"))!!
        assertEquals(200, r.statusCode); assertEquals("text/html", r.mimeType)
        assertTrue("lib/three/build/three.module.js" in r.data.bufferedReader().readText())
        assertEquals("text/javascript", w.shouldInterceptRequest(web, istek("$ev/oyun.js"))!!.mimeType)
        assertEquals("font/woff2", w.shouldInterceptRequest(web, istek("$ev/lib/font/alegreya-sc/files/alegreya-sc-latin-900-normal.woff2"))!!.mimeType)
        assertEquals(404, w.shouldInterceptRequest(web, istek("$ev/yok.js"))!!.statusCode)
        assertEquals(404, w.shouldInterceptRequest(web, istek("https://example.com/index.html"))!!.statusCode)
        assertTrue(w.shouldOverrideUrlLoading(web, istek("https://example.com/")))

        // oyunun çağırdığı köprü
        val k = s.getJavascriptInterface("NSKabuk")
        assertNull(k.cagir("oku", "ns-x")); k.cagir("yaz", "ns-x", "{\"a\":1}"); assertEquals("{\"a\":1}", k.cagir("oku", "ns-x")); k.cagir("sil", "ns-x"); assertNull(k.cagir("oku", "ns-x"))
        k.cagir("panoya", "NSD-deneme"); assertEquals("NSD-deneme", k.cagir("pano"))
        assertEquals(4, (k.cagir("kenar") as String).split(',').size)
        k.cagir("yon", "dikey"); shadowOf(Looper.getMainLooper()).idle(); assertEquals(ActivityInfo.SCREEN_ORIENTATION_USER_PORTRAIT, a.requestedOrientation); assertEquals("dikey", k.cagir("yonOku"))
        k.cagir("hz", 60); shadowOf(Looper.getMainLooper()).idle(); assertEquals(60f, a.window.attributes.preferredRefreshRate, .01f)
        k.cagir("hz", 0); shadowOf(Looper.getMainLooper()).idle(); assertEquals(0f, a.window.attributes.preferredRefreshRate, .01f)
        assertEquals(BuildConfig.VERSION_NAME, k.cagir("surum")); assertNotNull(k.cagir("yeni"))

        // geri tuşu oyuna soruluyor, duraklatınca oyuna haber gidiyor
        @Suppress("DEPRECATION") a.onBackPressed(); assertTrue("nsGeri" in s.lastEvaluatedJavascript)
        c.pause(); assertTrue("nsDur(1)" in s.lastEvaluatedJavascript); c.resume(); assertTrue("nsDur(0)" in s.lastEvaluatedJavascript)
        k.cagir("cik"); shadowOf(Looper.getMainLooper()).idle(); assertTrue(a.isFinishing)
        c.pause().stop().destroy()
    }

    @Test @Config(sdk = [35])
    fun yonHatirlanir() {
        val c = Robolectric.buildActivity(AnaEkran::class.java).setup()
        shadowOf(webBul(c.get().window.decorView)!!).getJavascriptInterface("NSKabuk").cagir("yon", "oto"); shadowOf(Looper.getMainLooper()).idle(); c.pause().stop().destroy()
        assertEquals(ActivityInfo.SCREEN_ORIENTATION_FULL_USER, Robolectric.buildActivity(AnaEkran::class.java).setup().get().requestedOrientation)
    }

    @Test @Config(sdk = [35])
    fun surumSirasi() {
        assertTrue(AnaEkran.dahaYeni("1.10", "1.9")); assertTrue(AnaEkran.dahaYeni("2.0", "1.9.9")); assertTrue(AnaEkran.dahaYeni("1.0.1", "1.0"))
        assertFalse(AnaEkran.dahaYeni("1.0", "1.0")); assertFalse(AnaEkran.dahaYeni("1.0", "1.1"))
    }
}
