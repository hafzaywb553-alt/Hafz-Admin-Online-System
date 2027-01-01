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

- APK: `Finance-App-V26-Backup-Print-Export.apk`
- د Android او HTML/JavaScript سرچینه: `offline-apk/`
- Native Android: `offline-apk/app/src/main/java/com/hafz/offlinefinance/MainActivity.java`
- د معاشونو، نېټو، محلي ذخیرې او تنظیماتو سرچینه: `offline-apk/app/src/main/assets/`
- د V25 اصلاحات او اتومات ازموینې: `offline-apk/tools/`
- د جوړولو Workflow: `.github/workflows/build-finance-v26-backup-print-export.yml`
- د مستقیم فایل شریکولو Workflow: `.github/workflows/build-finance-v26-backup-print-export.yml`

**V26 مشخصات:** Package `com.hafz.offlinefinance.v26`، Version `2.6`، Version Code `26`، لږ تر لږه Android `6.0 / API 23`.

APK SHA-256:
`د V26 نوی SHA-256 د GitHub Release سره د checksum فایل په بڼه خپرېږي`

## د دوو اپلیکیشنونو د جلا ساتلو اصول

- د کره کمیسیون سیستم آنلاین دی او د Firebase له لارې کار کوي.
- د مالي مدیریت اپلیکیشن آفلاین دی؛ محلي معلومات یې له Firebase سره نه ګډېږي.
- د Firebase Hosting تنظیم د دواړو APK فایلونو او د `offline-apk/` د سرچینو فولډر د آنلاین وېب‌پاڼې له خپرولو څخه مستثنا کوي.
- په Repository کې د نصب وړ APK فایلونه یوازې همدا دوه دي.


### د V26 غوښتل شوي آفلاین امکانات

- د محلي معلوماتو JSON بیک‌اپ جوړول او د فایل له لارې بېرته راګرځول.
- د هرې اصلي برخې چاپ د Android Print خدمت له لارې.
- د هرې برخې معلومات په اصلي XLSX بڼه خوندي کول.
- د هرې برخې PDF او XLSX فایلونه له نورو سره شریکول.
- د نویو امکاناتو ترڅنګ آفلاین SVG آیکنونه.

**د معلوماتو د انتقال یادونه:** V26 د V25 څخه جلا Android package لري، ځکه د پخواني debug signing key شتون نه لري. د V25 محلي معلومات په اتومات ډول V26 ته نه انتقالېږي. V25 مه حذفوئ تر څو چې پخواني ثبتونه مو ورته اړتیا ولري.
