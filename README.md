# د حافظ د دوو اپلیکیشنونو Repository

په دې Repository کې یوازې دوه اپلیکیشنونه ساتل کېږي.

## ۱) د افغانستان اسلامي امارت د کره کمیسیون د فورمو د ثبت او مدیریت سیسټم

**ډول:** بشپړ آنلاین

- APK: `karah-commission.apk`
- ویب‌اپ: د Repository په اصلي root کې
- ننوتل: `login.html`
- اصلي پاڼه: `index.html`
- Firebase پروژه: `hafz-admin-online-system`
- د Authentication او Cloud Firestore سرچینې: `firebase.js`, `firestore.rules`
- د فورمو، کارکوونکو/مدیر، لټون، راپورونو، تنظیماتو، PWA او اړوندو برخو فایلونه په root کې دي.
- آنلاین خپرول: `.github/workflows/firebase-hosting.yml`
- د رسمي APK ډاونلوډ/شریکولو برخه د ننوتلو پاڼې په دننه کې موجوده ده.

## ۲) د مالي مدیریت اپلیکیشن

**ډول:** بشپړ آفلاین

- APK: `Finance-App-V25-Keyboard-Focus-Fix.apk`
- د Android او HTML/JavaScript سرچینه: `offline-apk/`
- Native Android: `offline-apk/app/src/main/java/com/hafz/offlinefinance/MainActivity.java`
- د معاشونو، نېټو، محلي ذخیرې او تنظیماتو سرچینه: `offline-apk/app/src/main/assets/`
- د V25 اصلاحات او اتومات ازموینې: `offline-apk/tools/`
- د جوړولو Workflow: `.github/workflows/build-finance-v25-keyboard-focus-fix.yml`
- د مستقیم فایل شریکولو Workflow: `.github/workflows/publish-finance-apk.yml`

**V25 مشخصات:** Package `com.hafz.offlinefinance.v25`، Version `2.5`، Version Code `25`، لږ تر لږه Android `6.0 / API 23`.

APK SHA-256:
`7ac6cf62799fe51616c721e08710360e00afbc389c737a1817d268dfa6c1340d`

## د دوو اپلیکیشنونو د جلا ساتلو اصول

- د کره کمیسیون سیستم آنلاین دی او د Firebase له لارې کار کوي.
- د مالي مدیریت اپلیکیشن آفلاین دی؛ محلي معلومات یې له Firebase سره نه ګډېږي.
- د Firebase Hosting تنظیم د دواړو APK فایلونو او د `offline-apk/` د سرچینو فولډر د آنلاین وېب‌پاڼې له خپرولو څخه مستثنا کوي.
- په Repository کې د نصب وړ APK فایلونه یوازې همدا دوه دي.
