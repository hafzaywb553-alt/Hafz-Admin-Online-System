plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

val configuredWebAppUrl = providers.gradleProperty("webAppUrl")
    .orElse("https://hafz-admin-online-system.web.app/")
    .get()
    .let { value -> if (value.endsWith("/")) value else "$value/" }

android {
    namespace = "com.hafz.admin.online"
    compileSdk = 35

    buildFeatures {
        buildConfig = true
    }

    defaultConfig {
        applicationId = "com.hafz.admin.online"
        minSdk = 23
        targetSdk = 34
        versionCode = 2
        versionName = "1.0.1"
        buildConfigField("String", "WEB_APP_URL", "\"$configuredWebAppUrl\"")
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.activity:activity-ktx:1.9.3")
    implementation("androidx.core:core-ktx:1.15.0")
}
