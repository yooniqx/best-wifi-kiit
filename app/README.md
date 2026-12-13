# Best Wi-Fi KIIT app shell

This Flutter shell packages the existing responsive finder as a WebView and targets Android and Windows. The page requires one-time location access at each speed test; the Android WebView bridge requests `locationWhenInUse` when the page asks for geolocation. It is source scaffolding; platform folders and downloadable builds must be generated with Flutter and verified on the target OS.

## Prepare platform folders

From this `app` folder, with Flutter and the Android/Windows build tools installed:

```powershell
flutter create --platforms=android,windows --org edu.kiit .
flutter pub get
```

The project page is bundled at `assets/best-wifi-kiit.html` (keep it in sync with the root prototype). Before building Android, add these permissions to `android/app/src/main/AndroidManifest.xml` inside `<manifest>`:

```xml
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
```

Then build:

```powershell
flutter build apk --release
flutter build windows --release
```

Android output is under `build/app/outputs/flutter-apk/`; Windows output is a folder under `build/windows/x64/runner/Release/` containing the `.exe` and required runtime files. Distribute the complete Windows folder, or package it with an installer tool; the `.exe` alone is not a portable app. Android Play Store release requires signing configuration.

The API address is configurable inside the page. `127.0.0.1` works only when the API runs on the same computer; Android must use an HTTPS hosted API address (or the development computer's LAN address with Android network settings adjusted). Do not ship database/admin secrets in this app.
