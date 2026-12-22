plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.maluku.boodschapman"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.maluku.boodschapman"
        minSdk = 26
        targetSdk = 34
        // GitHub Actions zet GITHUB_RUN_NUMBER: elke build een hogere versie
        val run = System.getenv("GITHUB_RUN_NUMBER")?.toIntOrNull()
        versionCode = 1000 + (run ?: 0)     // eigen repo sinds build 2.x: altijd hoger dan de oude 1.x
        versionName = if (run != null) "2.$run" else "2.0-dev"
    }

    // Altijd dezelfde sleutel, zodat elke update over de oude app heen installeert
    signingConfigs {
        create("boodschapman") {
            storeFile = rootProject.file("boodschapman.keystore")
            storePassword = "android"
            keyAlias = "androiddebugkey"
            keyPassword = "android"
        }
    }

    buildTypes {
        debug {
            signingConfig = signingConfigs.getByName("boodschapman")
        }
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("boodschapman")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    lint {
        abortOnError = false
        checkReleaseBuilds = false
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.webkit:webkit:1.12.1")
}
