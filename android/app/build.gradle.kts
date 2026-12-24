import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// Sürüm: her yeni APK'da ikisini de artır. Kod artmazsa telefon üstüne kurmaz.
val surumAd = "1.1"
val surumKod = 2

// İmza bilgisi depoda durmaz: imza.properties dosyasından ya da GitHub'ın gizli değerlerinden gelir.
// Aynı anahtarla imzalanan yeni sürüm eskisinin üstüne kurulur, kayıtlar silinmez.
val imza = Properties().apply {
    val f = rootProject.file("imza.properties")
    if (f.exists()) f.inputStream().use { load(it) }
}
fun gizli(ad: String): String? = System.getenv(ad)?.takeIf { it.isNotBlank() } ?: imza.getProperty(ad)

android {
    namespace = "com.ns.demirdag"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.ns.demirdag"
        minSdk = 26
        targetSdk = 36
        versionCode = surumKod
        versionName = surumAd
        buildConfigField("String", "DEPO", "\"sametak2802/ns-demirdag\"")
    }
    buildFeatures { buildConfig = true }

    signingConfigs {
        create("ns") {
            gizli("IMZA_DOSYA")?.let { storeFile = rootProject.file(it) }
            storePassword = gizli("IMZA_SIFRE")
            keyAlias = "ns-demirdag"
            keyPassword = gizli("IMZA_SIFRE")
        }
    }
    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("ns").takeIf { it.storeFile != null }
        }
        debug { applicationIdSuffix = ".deneme" }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    sourceSets["main"].assets.srcDir(layout.buildDirectory.dir("oyun"))
    testOptions {
        unitTests.isIncludeAndroidResources = true
        // deneme için gereken Android kütüphanesi başka yerden inecekse: -Drobolectric.dependency.repo.url=...
        unitTests.all { t -> System.getProperties().forEach { (k, v) -> if ("$k".startsWith("robolectric.")) t.systemProperty("$k", v) }; t.maxHeapSize = "2g" }
    }
}

kotlin { compilerOptions { jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17) } }

dependencies {
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.16.1")
}

// Oyunun dosyalarını APK'nın içine koyar. three.js ve yazı tipleri internetten değil kutuphane/ klasöründen gelir.
val oyunuTopla by tasks.registering(Sync::class) {
    val kok = rootProject.projectDir.parentFile
    from(File(kok, "dag")) {
        exclude("kapak.jpg", "**/*.md")
        filesMatching("index.html") {
            filteringCharset = "UTF-8"
            filter { s ->
                s.replace(Regex("""https://cdn\.jsdelivr\.net/npm/three@[0-9.]+/"""), "./lib/three/")
                    .replace(Regex("""https://cdn\.jsdelivr\.net/npm/@fontsource/([a-z-]+)@[0-9.]+/"""), "lib/font/$1/")
            }
        }
    }
    from(File(kok, "kutuphane")) { into("lib") }
    into(layout.buildDirectory.dir("oyun/oyun"))
    doLast {
        val d = File(destinationDir, "index.html").readText()
        check("lib/three/build/three.module.js" in d) { "three.js adresi index.html içinde bulunamadı" }
        check("https://" !in d.replace("http://www.w3.org", "")) { "index.html hâlâ internetten bir şey istiyor" }
    }
}
tasks.named("preBuild") { dependsOn(oyunuTopla) }
