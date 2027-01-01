plugins {
    id("com.android.application")
}

// Fusion Icons: a raster pack built from the images his model generated. Its own application id
// so it installs beside ZR7PACK and he can switch between them in the launcher.
android {
    namespace = "com.fusionicons.app"
    compileSdk = 37
    buildToolsVersion = "37.0.0"

    defaultConfig {
        applicationId = "com.fusionicons.app"
        minSdk = 33
        targetSdk = 37
        versionCode = 2
        versionName = "0.2"
    }

    signingConfigs {
        create("release") {
            storeFile = file("../../keystore/release.jks")
            storePassword = System.getenv("KEYSTORE_PASSWORD") ?: "probe-orchard-2026"
            keyAlias = System.getenv("KEY_ALIAS") ?: "iconpack"
            keyPassword = System.getenv("KEY_PASSWORD") ?: "probe-orchard-2026"
        }
    }

    buildTypes {
        release {
            // same reason as the main pack: R8 cannot finish inside this box, and this app is
            // resources plus one activity
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("release")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
