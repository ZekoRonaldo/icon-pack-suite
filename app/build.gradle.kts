plugins {
    // AGP 9 carries built-in Kotlin support; applying kotlin-android is an error there.
    id("com.android.application")
    id("org.jetbrains.kotlin.plugin.compose")
}

android {
    namespace = "com.zeko.iconpack"
    compileSdk = 37
    buildToolsVersion = "37.0.0"

    defaultConfig {
        minSdk = 33
        targetSdk = 37
        versionCode = 2
        versionName = "0.2-orchard"
    }

    flavorDimensions += "style"
    productFlavors {
        // Phase 1 ships orchard only; the rest are declared so Phase 2 is a data change.
        create("orchard") {
            dimension = "style"
            applicationId = "com.ZeronePacks.ZR7edition.orchard"
            resValue("string", "pack_name", "Orchard")
        }
        create("horizon") {
            dimension = "style"
            applicationId = "com.ZeronePacks.ZR7edition.horizon"
            resValue("string", "pack_name", "Horizon")
        }
        create("tangerine") {
            dimension = "style"
            applicationId = "com.ZeronePacks.ZR7edition.tangerine"
            resValue("string", "pack_name", "Tangerine")
        }
        create("breeze") {
            dimension = "style"
            applicationId = "com.ZeronePacks.ZR7edition.breeze"
            resValue("string", "pack_name", "Breeze")
        }
        create("petal") {
            dimension = "style"
            applicationId = "com.ZeronePacks.ZR7edition.petal"
            resValue("string", "pack_name", "Petal")
        }
        create("acrylic") {
            dimension = "style"
            applicationId = "com.ZeronePacks.ZR7edition.acrylic"
            resValue("string", "pack_name", "Acrylic")
        }
        create("zr7pack") {
            dimension = "style"
            applicationId = "com.ZeronePacks.ZR7edition.zr7pack"
            resValue("string", "pack_name", "ZR7PACK")
            versionName = "0.1.3-zr7pack"
            versionCode = 5
        }
        create("tonal") {
            dimension = "style"
            applicationId = "com.ZeronePacks.ZR7edition.tonal"
            resValue("string", "pack_name", "Tonal")
        }
    }

    signingConfigs {
        create("release") {
            storeFile = file(System.getenv("KEYSTORE_PATH") ?: "../keystore/release.jks")
            storePassword = System.getenv("KEYSTORE_PASSWORD") ?: "probe-orchard-2026"
            keyAlias = System.getenv("KEY_ALIAS") ?: "iconpack"
            keyPassword = System.getenv("KEY_PASSWORD") ?: "probe-orchard-2026"
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = signingConfigs.getByName("release")
        }
    }

    buildFeatures {
        compose = true
        resValues = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

dependencies {
    implementation(platform("androidx.compose:compose-bom:2026.08.00"))
    implementation("androidx.activity:activity-compose:1.13.1")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.ui:ui")
}
