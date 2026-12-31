plugins {
    // AGP 9 carries built-in Kotlin support; applying kotlin-android is an error there.
    id("com.android.application")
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
            versionName = "0.1.5-zr7pack"
            versionCode = 7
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
        resValues = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

// ZR7PACK ships no code worth shrinking: resources plus one activity, ~3MB either way.
// R8 minification pushed this build past the machine's memory and killed the daemon, so it is
// off for this flavour only. Every other flavour keeps the release build type's R8 settings.
androidComponents {
    beforeVariants(selector().withFlavor("style" to "zr7pack")) { builder ->
        if (!providers.gradleProperty("zr7packMinify").isPresent) {
            (builder as com.android.build.api.variant.CanMinifyCodeBuilder).isMinifyEnabled = false
        }
    }
}

// The drawables are generated from tools/data/zr7pack.json, and a committed tree can carry stale
// raster artefacts. Running the generator as part of the build means "gradle assembleZr7packRelease"
// on its own always produces the vector pack: there is no path left that ships webp illustrations.
val generateZr7packDrawables = tasks.register<Exec>("generateZr7packDrawables") {
    group = "build"
    description = "Regenerate ZR7PACK vector drawables from tools/data/zr7pack.json"
    workingDir = rootProject.projectDir
    commandLine("python3", "tools/generate.py", "--pack=zr7pack")
    inputs.file(rootProject.file("tools/data/zr7pack.json"))
    inputs.dir(rootProject.file("tools/glyphs"))
    outputs.dir(rootProject.file("app/src/zr7pack/res/drawable"))
    outputs.dir(rootProject.file("app/src/zr7pack/res/drawable-xxxhdpi"))
}

tasks.configureEach {
    if (name.startsWith("mergeZr7pack") || name == "preZr7packReleaseBuild" || name == "preZr7packDebugBuild") {
        dependsOn(generateZr7packDrawables)
    }
}

dependencies {
    // No Compose, no AndroidX UI: this pack is resources plus one plain-View activity. Keeping
    // the dex at a few hundred KB is the difference between a 3MB pack and a 24MB one.
}
