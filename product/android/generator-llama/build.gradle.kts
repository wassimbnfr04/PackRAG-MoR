plugins { id("com.android.library") }
android {
    namespace = "org.packrag.generator"
    compileSdk = 37
    ndkVersion = "30.0.16248370"
    defaultConfig {
        minSdk = 28
        ndk { abiFilters += if(providers.gradleProperty("packragEmulatorNative").orNull=="true") listOf("arm64-v8a","x86_64") else listOf("arm64-v8a") }
    }
    // Demo builds reuse the verified JNI binaries from the installed November 5 APK.
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
}
dependencies {
    implementation(project(":security-crypto")); api(project(":generator-api"))
    testImplementation("junit:junit:4.13.2")
}
