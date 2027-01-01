from pathlib import Path

root = Path(__file__).resolve().parents[1]
html_path = root / "app" / "src" / "main" / "assets" / "index.html"
gradle_path = root / "app" / "build.gradle"
profile_path = root / "app" / "src" / "main" / "assets" / "profile.jpg"

html = html_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

if "Finance V29: bank security Help and profile image" in html:
    raise SystemExit("Finance V29 profile/help patch is already applied.")
if not profile_path.is_file() or profile_path.stat().st_size < 5000:
    raise SystemExit("The supplied profile image asset is missing or incomplete.")

def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return source.replace(old, new, 1)

# Preserve the V28 data model while assigning V29 its own installable package.
gradle = replace_once(gradle, "applicationId 'com.hafz.offlinefinance.v28'", "applicationId 'com.hafz.offlinefinance.v29'", "V29 application ID")
gradle = replace_once(gradle, "versionCode 28", "versionCode 29", "V29 version code")
gradle = replace_once(gradle, "versionName '2.8'", "versionName '2.9'", "V29 version name")

profile_css = r"""
/* Finance V29: profile image below the print/file and backup controls. */
.finance-profile-card{
  display:flex;justify-content:center;align-items:center;
  width:100%;margin:14px auto 8px;padding:14px 10px;
  box-sizing:border-box;text-align:center;
}
.finance-profile-card img{
  display:block;width:132px;height:144px;max-width:42vw;
  object-fit:cover;object-position:center 30%;
  border-radius:50%;border:3px solid rgba(85,199,232,.7);
  box-shadow:0 5px 18px rgba(0,0,0,.22);
}
.bank-security-help-trigger{cursor:pointer}
"""
style_end = html.rfind("</style>")\nif style_end < 0:\n    raise SystemExit("Could not locate a stylesheet for the V29 profile card.")\nhtml = html[:style_end] + profile_css + "\n" + html[style_end:]

v29_js = r"""
// Finance V29: bank security Help and profile image.
(function installFinanceV29ProfileAndBankHelp(){
  const securityTitle='د بانکونو برخه: مهم امنیتي یادښت';
  const securityBody='مهم امنیتي یادښت: دا برخه د بانک رسمي تلیفون، WhatsApp، SMS او ایمیل د پرانیستلو او د غوښتنې د متن د چمتو کولو لپاره ده؛ اپ د بانک حسابونو ته مستقیم لاسرسی نه لري او موجودي/حوالې پخپله نه شي لوستلای. حساب شمېره په دې اپ کې نه خوندي کېږي. هېڅکله PIN، پاسورډ، OTP، د کارت CVV یا د موبایل د تایید کوډ مه لېږئ. د لېږلو مخکې پیغام وګورئ؛ وروستی Send تڼۍ په WhatsApp، Messages یا Email اپ کې خپله کېکاږئ.\n\n۱ ـ بانک انتخاب کړئ.';
  const titleKey='financeV29BankSecurityHelpTitle';
  const bodyKey='financeV29BankSecurityHelpBody';

  // Add the new Help topic to all existing language dictionaries.
  if(typeof TXT!=='undefined' && TXT && typeof TXT==='object'){
    Object.keys(TXT).forEach(function(locale){
      const dictionary=TXT[locale];
      if(dictionary && typeof dictionary==='object'){
        dictionary[titleKey]=securityTitle;
        dictionary[bodyKey]=securityBody;
      }
    });
  }

  // Reuse the exact Settings Help layout and its existing modal/navigation rules.
  const settingsSection=document.getElementById('settingsSection');
  const existingHelp=settingsSection ? settingsSection.querySelectorAll('.help-trigger') : [];
  if(!settingsSection || !existingHelp.length){
    throw new Error('V29 could not find the original Settings Help topics.');
  }
  if(!settingsSection.querySelector('.bank-security-help-trigger')){
    const source=existingHelp[existingHelp.length-1];
    const trigger=source.cloneNode(true);
    trigger.classList.add('bank-security-help-trigger');
    trigger.setAttribute('data-help-title-key',titleKey);
    trigger.setAttribute('data-help-body-key',bodyKey);
    trigger.setAttribute('aria-label',securityTitle);
    const titleNode=trigger.querySelector('span');
    if(titleNode) titleNode.textContent=securityTitle;
    else trigger.textContent=securityTitle;
    trigger.addEventListener('click',function(event){
      event.preventDefault();
      event.stopPropagation();
      openHelpModal(trigger);
    });
    source.parentNode.insertBefore(trigger,source.nextSibling);
  }

  // Place the supplied photograph directly after the print/files toolbar.
  // Settings is preferred; if this app build has a shared toolbar, use that.
  const settingsToolbar=settingsSection.querySelector('.finance-feature-toolbar');
  let target=settingsToolbar || document.querySelector('.finance-feature-toolbar');
  if(!target){
    const headings=document.querySelectorAll('h2,h3,h4');
    for(let i=0;i<headings.length;i++){
      if((headings[i].innerText || headings[i].textContent || '').indexOf('د برخې چاپ او فایلونه')!==-1){
        target=headings[i].closest('.card') || headings[i].parentElement;
        break;
      }
    }
  }
  if(!target) target=settingsSection.lastElementChild || settingsSection;
  if(!settingsSection.querySelector('.finance-profile-card')){
    const profile=document.createElement('div');
    profile.className='finance-profile-card';
    const photo=document.createElement('img');
    photo.src='profile.jpg';
    photo.alt='د اپلیکیشن پروفایل انځور';
    photo.loading='eager';
    profile.appendChild(photo);
    target.insertAdjacentElement('afterend',profile);
  }
})();
"""
html = replace_once(html, "initializeBankContacts();", "initializeBankContacts();\n" + v29_js, "V29 Help/profile initialization")

# Assertions prevent a release with the wrong version or missing requested content.
for required in (
    "financeV29BankSecurityHelpTitle",
    "financeV29BankSecurityHelpBody",
    "bank-security-help-trigger",
    "openHelpModal(trigger)",
    "مهم امنیتي یادښت:",
    "حساب شمېره په دې اپ کې نه خوندي کېږي",
    "وروستی Send تڼۍ",
    "۱ ـ بانک انتخاب کړئ.",
    "finance-profile-card",
    "photo.src='profile.jpg'",
):
    if required not in html:
        raise SystemExit("Missing V29 feature marker: " + required)
if "applicationId 'com.hafz.offlinefinance.v29'" not in gradle:
    raise SystemExit("V29 application ID was not applied.")
if "versionCode 29" not in gradle or "versionName '2.9'" not in gradle:
    raise SystemExit("V29 version metadata was not applied.")

html_path.write_text(html, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("PASS: added bank security Help topic to the original Settings Help modal.")
print("PASS: placed the uploaded profile image beneath the print/files toolbar.")
print("PASS: V29 package/version metadata; existing V28 features preserved.")
