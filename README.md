# د حافظ د دوو اپلیکیشنونو Repository

په دې Repository کې یوازې دوه جلا اپلیکیشنونه ساتل کېږي. د دواړو APK فایلونه او اړوند سرچینې په جلا ډول تنظیم شوي دي.

## ۱) د افغانستان اسلامي امارت د کره کمیسیون د فورمو د ثبت او مدیریت سیسټم

**حالت:** بشپړ آنلاین — د انټرنېټ، Firebase Authentication او Cloud Firestore له لارې کار کوي.

- ویب‌اپ سرچینې د Repository په اصلي root کې دي.
- اصلي APK: `karah-commission.apk`
- د پیل پاڼه: `index.html`
- د ننوتلو پاڼه: `login.html`
- د فورمو، راپورونو، لټون، مدیر، تنظیماتو، حضور، PWA او اړوندو خدماتو فایلونه په root کې ساتل شوي دي.
- Firebase پروژه: `hafz-admin-online-system`
- Firebase configuration: `.firebaserc`, `firebase.json`, `firestore.rules`
- د آنلاین Hosting د خپرولو Workflow: `.github/workflows/firebase-hosting.yml`

د `offline-apk/` فولډر د Firebase Hosting له خپرولو څخه په `firebase.json` کې مستثنا شوی، څو آفلاین اپ د آنلاین کمیسیون د ویب‌اپ برخه ونه ګرځي.

## ۲) د مالي مدیریت اپلیکیشن

**حالت:** بشپړ آفلاین — اصلي محاسبات او معلومات د موبایل په محلي WebView ذخیره کې ساتل کېږي؛ د عادي کار لپاره Firebase یا سرور ته اړتیا نه لري.

- اصلي APK: `offline-apk/Finance-App-V25-Keyboard-Focus-Fix.apk`
- Android Source: `offline-apk/app/src/main/`
- د معاشونو او نېټو HTML/JavaScript سرچینه: `offline-apk/app/src/main/assets/`
- د Android Native برخه: `offline-apk/app/src/main/java/com/hafz/offlinefinance/MainActivity.java`
- د Gradle او Manifest تنظیمات: `offline-apk/`
- د V25 اصلاحاتو او ازموینو سکریپټونه: `offline-apk/tools/`
- د جوړولو Workflow: `.github/workflows/build-finance-v25-keyboard-focus-fix.yml`

د V25 ثابت مشخصات:
- Package: `com.hafz.offlinefinance.v25`
- Version: `2.5` / versionCode `25`
- Minimum Android: `6.0 (API 23)`
- APK SHA-256: `7ac6cf62799fe51616c721e08710360e00afbc389c737a1817d268dfa6c1340d`

## مهمه د ساتنې قاعده

دا دوه اپلیکیشنونه جلا دي. د آنلاین کمیسیون Firebase، ویب‌پاڼې، Firestore Rules او APK باید د مالي مدیریت آفلاین سرچینو یا ډیټابېس سره ګډ نه شي. همدارنګه د مالي مدیریت آفلاین APK باید د کمیسیون په آنلاین Hosting کې خپور نه شي.

د V25 له APK څخه د معلوماتو د ساتلو/بېرته راوستلو پر مهال د موبایل محلي ذخیره جلا بیک‌اپ کړئ؛ د APK بیا نصب یا د اپ معلوماتو پاکول محلي معلومات اغېزمنولای شي.
