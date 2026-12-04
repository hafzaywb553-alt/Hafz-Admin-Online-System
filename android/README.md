# Hafz Admin Online System — Android package

This Android application is a native WebView client for the existing production web application:
`https://hafz-admin-online-system.web.app/`.

It does not clone the database or replace Firebase. Authentication, records, permissions, reports and documents continue to use the existing Firebase project and the same hosted application. Internet access is required for sign-in and live operations. Firestore's existing local cache may display previously fetched data, but this package does not claim an offline write queue.

## Android compatibility
- Minimum Android version: Android 6.0 (API 23).
- Build target: API 34.
- JavaScript and DOM storage are enabled for the existing Firebase web client.
- Android file picker is wired to HTML file input fields.
- Camera and microphone requests are granted only after Android runtime permission prompts.
- The soft keyboard uses resize behavior so focused form fields have room to remain visible.
- File exports can use Android's system Save As dialog through the native bridge.
- Only the official HTTPS app host is opened inside the WebView; external links are handed to Android.

## Build
The repository workflow `.github/workflows/build-android-apk.yml` builds a debug-signed, installable APK and uploads it as a GitHub Actions artifact. Builds on the feature branch point at the PR preview website; builds on `main` point at the production website. The verified v1.0.1 test APK was produced by GitHub Actions run #3 and passed APK signature and ZIP-integrity checks. Its SHA-256 is `dc031d2c86430c2800edff9eb335753cc759e865eb1de442f76c0674a2343d79`. This makes it possible to test a candidate UI without publishing it to production. A debug APK is for direct testing/sideloading and is not a Play Store release. A production signing key must be provisioned securely before publishing a signed release APK.

## Verification limits
A successful Android build proves compilation and APK packaging. It does not replace real-device checks of Firebase login, file picking, camera access, keyboard resize, downloads, and every app workflow.
