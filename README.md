# Finance App V25 — Keyboard Focus Fix

This repository is the preserved source and APK baseline for the exact **Finance-App-V25-Keyboard-Focus-Fix.apk** supplied for this project.

## Verified APK identity

- File: `Finance-App-V25-Keyboard-Focus-Fix.apk`
- SHA-256: `7ac6cf62799fe51616c721e08710360e00afbc389c737a1817d268dfa6c1340d`
- Android package: `com.hafz.offlinefinance.v25`
- Version: `2.5` (version code `25`)
- Minimum Android: `6.0 / API 23`
- Target Android: `API 35`

## Source of truth

- `offline-apk/app/src/main/assets/index.html.gz.*` contains the verified base HTML in split/compressed form. The V25 workflow restores it before applying the approved V19–V25 changes.
- `offline-apk/app/src/main/java/com/hafz/offlinefinance/MainActivity.java` contains the native Android WebView, biometric, file-sharing and keyboard-window integration base.
- `offline-apk/app/src/main/AndroidManifest.xml`, Gradle files and `res/` contain the Android package and build configuration.
- `offline-apk/tools/` contains the V25 build patches and regression tests.

The generated `index.html` is intentionally not stored as a competing editable source: the build workflow recreates it from the compressed base and applies the versioned patches in order.

## Rebuild baseline

Open GitHub Actions and manually run **Build Finance V25 - Keyboard Focus Fix**. The workflow verifies the package metadata, Android compatibility, universal APK layout, inline JavaScript and the V25 regression tests, then uploads the APK as a workflow artifact.

The workflow is manual-only so this frozen V25 reference build does not replace or overwrite its published release when later approved source changes are committed.

## Important compatibility note

V25 uses a distinct package ID and a debug signing identity because the prior V24 signing key was unavailable. V24 local data is not automatically transferred to V25, and a future update that installs over V25 must use the matching signing key. Preserve the APK and export any important app data before reinstalling or clearing app storage.
