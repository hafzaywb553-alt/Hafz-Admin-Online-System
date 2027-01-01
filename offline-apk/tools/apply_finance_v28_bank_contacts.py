from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
html_path = root / "app" / "src" / "main" / "assets" / "index.html"
java_path = root / "app" / "src" / "main" / "java" / "com" / "hafz" / "offlinefinance" / "MainActivity.java"
gradle_path = root / "app" / "build.gradle"

html = html_path.read_text(encoding="utf-8")
java = java_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return source.replace(old, new, 1)

if 'id="bankSection"' in html or "const BANK_DIRECTORY=" in html:
    raise SystemExit("Finance V28 Afghanistan bank contact section is already applied.")

# The official DAB list is 11 currently operational banks: 3 state-owned,
# 7 private and one foreign bank branch. The channels below use public
# official bank / DAB contacts. Missing WhatsApp/SMS channels stay unavailable.
nav_contact_pattern = re.compile(
    r'(<a class="nav-btn"[^>]*data-section="contactSection"[^>]*>[\s\S]*?</a>)(\s*)(<a class="nav-btn"[^>]*data-section="settingsSection"[^>]*>)'
)
bank_nav = r'''  <a class="nav-btn" href="hafz://nav/banks" data-section="bankSection" aria-label="بانکي اړیکې">
    <svg class="nav-icon bank-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9h18L12 3 3 9Z"/><path d="M5 9v9M9 9v9M15 9v9M19 9v9M3 21h18M2 18h20"/></svg>
    <span>بانکي اړیکې</span>
  </a>
'''
html, nav_count = nav_contact_pattern.subn(
    lambda m: m.group(1) + m.group(2) + bank_nav + m.group(3),
    html,
    count=1,
)
if nav_count != 1:
    raise SystemExit("Could not insert the fifth tab immediately after the existing contact tab.")

bank_section = r'''<section id="bankSection" class="hidden">
  <div class="card">
    <div class="card-head">
      <div class="grow">
        <h2><svg class="section-icon bank-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9h18L12 3 3 9Z"/><path d="M5 9v9M9 9v9M15 9v9M19 9v9M3 21h18M2 18h20"/></svg><span>د افغانستان بانکونه او اړیکې</span></h2>
        <p class="muted">بانک وټاکئ، د حساب شمېره ولیکئ او د موجودي یا وروستیو حوالو غوښتنه چمتو کړئ.</p>
      </div>
    </div>

    <div class="notice bank-notice">
      <b>مهم امنیتي یادښت:</b>
      دا برخه د بانک رسمي تلیفون، WhatsApp، SMS او ایمیل د پرانیستلو او د غوښتنې د متن د چمتو کولو لپاره ده؛ اپ د بانک حسابونو ته مستقیم لاسرسی نه لري او موجودي/حوالې پخپله نه شي لوستلای.
      حساب شمېره په دې اپ کې نه خوندي کېږي. هېڅکله PIN، پاسورډ، OTP، د کارت CVV یا د موبایل د تایید کوډ مه لېږئ.
      د لېږلو مخکې پیغام وګورئ؛ وروستی Send تڼۍ په WhatsApp، Messages یا Email اپ کې خپله کېکاږئ.
    </div>

    <div class="grid">
      <label><span>۱ ـ بانک انتخاب کړئ</span><select id="bankSelect"><option value="">بانک انتخاب کړئ...</option></select></label>
      <label><span>۲ ـ د حساب شمېره</span><input id="bankAccount" type="text" inputmode="text" autocomplete="off" autocapitalize="characters" placeholder="د خپل بانک حساب شمېره ولیکئ"></label>
      <label><span>۳ ـ د حساب د خاوند نوم (اختیاري)</span><input id="bankOwner" type="text" autocomplete="off" placeholder="ستاسو نوم"></label>
      <label><span>۴ ـ د غوښتنې ډول</span>
        <select id="bankRequestType">
          <option value="both">موجودي او وروستۍ داخل/وتلې حوالې</option>
          <option value="balance">یوازې د حساب موجودي</option>
          <option value="incoming">وروستۍ داخل شوې حواله</option>
          <option value="outgoing">وروستۍ زما لخوا شوې حواله</option>
          <option value="statement">د وروستیو حسابي حرکتونو سټېټمنټ</option>
        </select>
      </label>
    </div>

    <div id="bankSelectedInfo" class="notice bank-selected-info">لومړی له لېست یا لاندې جدول څخه بانک انتخاب کړئ.</div>

    <label class="bank-message-label"><span>۵ ـ د لېږلو لپاره چمتو پیغام (کتل او سمول یې کولای شئ)</span>
      <textarea id="bankMessage" rows="11" spellcheck="false" placeholder="د بانک له انتخاب او د حساب شمېرې له لیکلو وروسته به پیغام دلته جوړ شي."></textarea>
    </label>

    <div class="bank-actions">
      <button type="button" class="btn bank-whatsapp" id="bankSendWhatsapp" disabled>WhatsApp پیغام</button>
      <button type="button" class="btn primary" id="bankSendSms" disabled>SMS پیغام</button>
      <button type="button" class="btn ok" id="bankSendEmail" disabled>ایمیل استول</button>
      <button type="button" class="btn ghost" id="bankCall" disabled>بانک ته زنګ</button>
      <button type="button" class="btn ghost" id="bankWebsite" disabled>رسمي وېبپاڼه</button>
    </div>
    <p class="small" id="bankChannelNote">WhatsApp یوازې د هغو بانکونو لپاره فعال دی چې رسمي WhatsApp شمېره یې خپره کړې وي. SMS د بانک خپره شوې موبایل اړیکه د پیغامونو په اپ کې پرانیزي؛ دا د بانک رسمي SMS Banking خدمت نه دی او د پیغام منل/ځواب تضمین نه دی.</p>
  </div>

  <div class="card">
    <h3>د افغانستان د بانکونو بشپړ جدول</h3>
    <p class="small">د بانک پر وړاندې د «انتخاب» تڼۍ کېکاږئ. د تماس شمېرې او ایمیلونه د خپرو شویو رسمي اړیکو له مخې دي.</p>
    <div class="table-wrap bank-directory-wrap">
      <table class="bank-directory">
        <thead><tr><th>د بانک نوم</th><th>ډول</th><th>رسمي اړیکه</th><th>ایمیل</th><th>شته چینلونه</th><th>انتخاب</th></tr></thead>
        <tbody id="bankTableRows"></tbody>
      </table>
    </div>
    <p class="small bank-source">د بانکونو د جواز او نوملړ مرجع: Da Afghanistan Bank (DAB). د بانکونو د اړیکو معلومات د بانکونو په رسمي پاڼو کې بیا تایید کړئ، ځکه شمېرې او د اړیکو لارې بدلېدای شي.</p>
  </div>
</section>
'''
settings_anchor = '<section id="settingsSection" class="hidden">'
if html.count(settings_anchor) != 1:
    raise SystemExit("Could not locate the original Settings section.")
html = html.replace(settings_anchor, bank_section + "\n" + settings_anchor, 1)

# Five-tab responsive navigation and bank UI styles; no existing theme variables are replaced.
bank_css = r'''
/* Finance V28: fifth bank tab and bank contact center */
.bottom{grid-template-columns:repeat(5,minmax(0,1fr))!important;gap:4px!important}
.bank-icon{color:#55c7e8}
.nav-btn[data-section="bankSection"].active{color:#55c7e8;background:rgba(85,199,232,.14);border-color:rgba(85,199,232,.62);box-shadow:inset 0 -3px 0 #55c7e8}
.bank-notice{border-color:rgba(255,212,102,.4);background:rgba(255,212,102,.07)}
.bank-selected-info{line-height:1.9;overflow-wrap:anywhere}
.bank-actions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;margin-top:11px}
.bank-actions .btn{width:100%;min-width:0}
.bank-actions .bank-whatsapp{background:#1fae65;color:#fff}
.bank-actions .btn:disabled{opacity:.38;filter:grayscale(.8);cursor:not-allowed}
.bank-message-label{margin-top:12px}
.bank-directory th,.bank-directory td{font-size:.9rem}
.bank-directory .bank-pick{min-height:38px;padding:7px 10px}
.bank-directory tr.bank-row-selected td{background:rgba(85,199,232,.09)}
.bank-source{margin-top:12px}
@media(max-width:780px){
 .bottom{gap:2px!important;padding-inline:4px}
 .nav-btn{font-size:clamp(.62rem,2.25vw,.76rem);padding-inline:1px;min-width:0}
 .nav-btn .nav-icon{width:21px;height:21px}
 .bank-directory td{grid-template-columns:35% 65%;font-size:.88rem}
 .bank-actions{grid-template-columns:1fr 1fr}
}
@media(max-width:360px){
 .bank-actions{grid-template-columns:1fr}
}
'''
html = replace_once(html, "</style>\n</head>", bank_css + "\n</style>\n</head>", "V28 bank CSS")

# Make all five tabs participate in the same single-section navigation controller.
show_old = r'''function showSection(id,btn){
  ['salarySection','dateSection','contactSection','settingsSection'].forEach(x=>{
    const section=$(x);
    if(section) section.classList.toggle('hidden',x!==id);
  });
  document.querySelectorAll('.nav-btn').forEach(x=>{
    const selected=x===btn;
    x.classList.toggle('active',selected);
    if(selected)x.setAttribute('aria-current','page');
    else x.removeAttribute('aria-current');
  });
}'''
show_new = r'''function showSection(id,btn){
  ['salarySection','dateSection','contactSection','bankSection','settingsSection'].forEach(x=>{
    const section=$(x);
    if(section) section.classList.toggle('hidden',x!==id);
  });
  document.querySelectorAll('.nav-btn').forEach(x=>{
    const selected=x===btn;
    x.classList.toggle('active',selected);
    if(selected)x.setAttribute('aria-current','page');
    else x.removeAttribute('aria-current');
  });
}'''
html = replace_once(html, show_old, show_new, "V28 five-section controller")

bank_js = r'''const BANK_DIRECTORY=[
{id:'bma',name:'بانک ملي افغان',type:'دولتي',phone:'+93202102119',phoneLabel:'+93 20 210 2119',sms:'',whatsapp:'',email:'info@bma.com.af',website:'https://www.bma.com.af'},
{id:'pashtany',name:'پښتني بانک',type:'دولتي',phone:'+93202103863',phoneLabel:'+93 20 210 3863',sms:'',whatsapp:'',email:'info@pashtanybank.com',website:'https://www.pashtanybank.com'},
{id:'newkabul',name:'نوی کابل بانک',type:'دولتي',phone:'+93791600800',phoneLabel:'020 222 2666 / +93 79 160 0800',sms:'+93791600800',whatsapp:'',email:'info@newkabulbank.af',website:'https://newkabulbank.af/contact'},
{id:'azizi',name:'عزیزي بانک',type:'خصوصي',phone:'+93701801515',phoneLabel:'1515 / +93 70 180 1515',sms:'+93701801515',whatsapp:'',email:'customerservice@azizibank.af',website:'https://azizibank.af/contact'},
{id:'aib',name:'افغانستان نړیوال بانک (AIB)',type:'خصوصي',phone:'+93202551700',phoneLabel:'+93 20 255 1700',sms:'',whatsapp:'',email:'info@aib.af',website:'https://www.aib.af'},
{id:'iba',name:'اسلامي بانک افغانستان',type:'خصوصي',phone:'+93729199997',phoneLabel:'2121 / +93 72 919 9997',sms:'+93729199997',whatsapp:'',email:'info@ibafg.af',website:'https://www.ibafg.com/en/contact'},
{id:'maiwand',name:'میوند بانک',type:'خصوصي',phone:'+93700700300',phoneLabel:'+93 20 270 0300 / +93 70 070 0300',sms:'+93700700300',whatsapp:'',email:'info@maiwandbank.com',website:'https://www.maiwandbank.com'},
{id:'aub',name:'افغان یونایټډ بانک',type:'خصوصي',phone:'+93704080808',phoneLabel:'+93 70 408 0808 / +93 70 275 5755',sms:'+93704080808',whatsapp:'93702755557',email:'info@afghanunitedbank.com',website:'https://www.afghanunitedbank.com/en/contact'},
{id:'fmfb',name:'د افغانستان لومړی مایکروفایننس بانک (FMFB-A)',type:'خصوصي',phone:'+93790010105',phoneLabel:'599 / +93 79 001 0105',sms:'+93790010105',whatsapp:'93790010104',email:'customerservices@fmfb.com.af',website:'https://fmfb.com.af/write-to-us-call/'},
{id:'ghazanfar',name:'غزنفر بانک',type:'خصوصي',phone:'+93798702020',phoneLabel:'2020 / +93 79 870 2020',sms:'+93798702020',whatsapp:'93798786786',email:'info@ghazanfarbank.com',website:'https://ghazanfarbank.com/contact/'},
{id:'nbp',name:'نیشنل بانک آف پاکستان – کابل څانګه',type:'بهرنی بانک / کابل څانګه',phone:'+93202302729',phoneLabel:'+93 20 230 2729 / +93 20 223 02739',sms:'',whatsapp:'',email:'info@nbp.com.af',website:'https://nbp.com.af/contact-us/'}
];
function bankEscape(value){
 return String(value==null?'':value).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
}
function bankSelected(){
 return BANK_DIRECTORY.find(bank=>bank.id===$('bankSelect').value)||null;
}
function bankChannels(bank){
 const items=[];
 if(bank.phone)items.push('تلیفون');
 if(bank.sms)items.push('SMS*');
 if(bank.whatsapp)items.push('WhatsApp');
 if(bank.email)items.push('ایمیل');
 return items.join('، ');
}
function renderBankDirectory(){
 $('bankSelect').innerHTML='<option value="">بانک انتخاب کړئ...</option>'+BANK_DIRECTORY.map(bank=>'<option value="'+bankEscape(bank.id)+'">'+bankEscape(bank.name)+'</option>').join('');
 $('bankTableRows').innerHTML=BANK_DIRECTORY.map(bank=>(
  '<tr data-bank-row="'+bankEscape(bank.id)+'">'+
  '<td data-label="د بانک نوم">'+bankEscape(bank.name)+'</td>'+
  '<td data-label="ډول">'+bankEscape(bank.type)+'</td>'+
  '<td data-label="رسمي اړیکه">'+bankEscape(bank.phoneLabel)+'</td>'+
  '<td data-label="ایمیل">'+bankEscape(bank.email)+'</td>'+
  '<td data-label="شته چینلونه">'+bankEscape(bankChannels(bank))+'</td>'+
  '<td data-label="انتخاب"><button type="button" class="btn ghost bank-pick" data-bank-pick="'+bankEscape(bank.id)+'">انتخاب</button></td></tr>'
 )).join('');
}
function bankRequestDescription(){
 const choices={
  both:'زما د حساب اوسنۍ موجودي، وروستۍ داخل شوې حواله او وروستۍ وتلې حواله را وښایئ. د حوالو نېټه، مبلغ، د حوالې شمېره او د مقابل لوري معلومات یوازې د بانک د مقرراتو او د حساب د خاوند د حق له مخې شریک کړئ.',
  balance:'زما د حساب اوسنۍ موجودي او د موجودو پیسو د لاسرسي وړ اندازه را وښایئ.',
  incoming:'زما حساب ته وروستۍ داخل شوې حواله را وښایئ؛ نېټه، مبلغ، د حوالې شمېره او د استوونکي معلومات که د بانک اصول اجازه ورکوي.',
  outgoing:'زما له حساب څخه وروستۍ وتلې حواله را وښایئ؛ نېټه، مبلغ، د حوالې شمېره او د مستفید معلومات که د بانک اصول اجازه ورکوي.',
  statement:'زما د حساب د وروستیو پنځو حسابي حرکتونو یا د سټېټمنټ د ترلاسه کولو خوندي طریقه را وښایئ.'
 };
 return choices[$('bankRequestType').value]||choices.both;
}
function updateBankMessage(){
 const bank=bankSelected();
 const account=$('bankAccount').value.trim();
 const owner=$('bankOwner').value.trim();
 const safeAccount=account.replace(/[\s-]/g,'');
 const validAccount=/^[A-Za-z0-9\/-]{4,40}$/.test(safeAccount);
 const hasRequest=!!bank&&validAccount;
 if(!bank||!account){
  $('bankMessage').value='';
  $('bankMessage').placeholder='بانک انتخاب او د حساب شمېره ولیکئ؛ چمتو پیغام به دلته ښکاره شي.';
 }else if(!validAccount){
  $('bankMessage').value='';
  $('bankMessage').placeholder='د حساب شمېره باید لږ تر لږه ۴ توري/عددونه ولري.';
 }else{
  $('bankMessage').value=[
   'محترمو د '+bank.name+' د مشتریانو خدمتونو مسؤلینو!',
   'السلام علیکم ورحمة الله وبرکاته',
   'زه ستاسو د بانک د حساب خاوند یم. د خپل هویت له رسمي تایید وروسته، مهرباني وکړئ د لاندې حساب په اړه معلومات راکړئ:',
   'د حساب شمېره: '+safeAccount,
   owner?'د حساب د خاوند نوم: '+owner:'',
   'زما غوښتنه: '+bankRequestDescription(),
   'که دا غوښتنه د دې چینل له لارې نه شي ترسره کېدای، مهرباني وکړئ د رسمي خوندي لارې او اړینو هویت‌تایید مرحلو لارښوونه وکړئ.',
   'یادونه: زه به PIN، پاسورډ، OTP یا د کارت CVV نه استوم.',
   'په درنښت'
  ].filter(Boolean).join('\n');
 }
 $('bankSendWhatsapp').disabled=!hasRequest||!bank.whatsapp;
 $('bankSendSms').disabled=!hasRequest||!bank.sms;
 $('bankSendEmail').disabled=!hasRequest||!bank.email;
 $('bankCall').disabled=!bank||!bank.phone;
 $('bankWebsite').disabled=!bank||!bank.website;
 if(bank){
  const details=[
   '<b>'+bankEscape(bank.name)+'</b>',
   'د اړیکې شمېره: '+bankEscape(bank.phoneLabel),
   'ایمیل: '+bankEscape(bank.email),
   'شته لارې: '+bankEscape(bankChannels(bank))
  ];
  if(!bank.whatsapp)details.push('مستقیم WhatsApp شمېره په رسمي سرچینه کې ونه موندل شوه؛ د بانک وېبپاڼه/ایمیل وکاروئ.');
  $('bankSelectedInfo').innerHTML=details.join('<br>');
 }else{
  $('bankSelectedInfo').textContent='لومړی له لېست یا لاندې جدول څخه بانک انتخاب کړئ.';
 }
 document.querySelectorAll('[data-bank-row]').forEach(row=>{
  row.classList.toggle('bank-row-selected',!!bank&&row.getAttribute('data-bank-row')===bank.id);
 });
}
function selectBank(bankId){
 if(!BANK_DIRECTORY.some(bank=>bank.id===bankId))return;
 $('bankSelect').value=bankId;
 updateBankMessage();
}
function bankCurrentMessage(){
 const text=$('bankMessage').value.trim();
 if(!bankSelected()||!$('bankAccount').value.trim()||text.length<40){
  alert('لومړی بانک انتخاب او د حساب شمېره ولیکئ.');
  return '';
 }
 return text;
}
function bankOpenUrl(url){
 if(window.NativeApp&&NativeApp.openUrl){NativeApp.openUrl(url);return;}
 window.open(url,'_blank');
}
function bankSendWhatsApp(){
 const bank=bankSelected(),message=bankCurrentMessage();
 if(!message||!bank||!bank.whatsapp)return;
 bankOpenUrl('https://wa.me/'+bank.whatsapp+'?text='+encodeURIComponent(message));
}
function bankSendSms(){
 const bank=bankSelected(),message=bankCurrentMessage();
 if(!message||!bank||!bank.sms)return;
 if(window.NativeApp&&NativeApp.composeSms){NativeApp.composeSms(bank.sms,message);return;}
 bankOpenUrl('sms:'+bank.sms+'?body='+encodeURIComponent(message));
}
function bankSendEmail(){
 const bank=bankSelected(),message=bankCurrentMessage();
 if(!message||!bank||!bank.email)return;
 const subject='د حساب د موجودۍ او وروستیو حوالو غوښتنه';
 if(window.NativeApp&&NativeApp.composeEmail){NativeApp.composeEmail(bank.email,subject,message);return;}
 bankOpenUrl('mailto:'+bank.email+'?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(message));
}
function bankCall(){
 const bank=bankSelected();
 if(!bank||!bank.phone)return;
 if(window.NativeApp&&NativeApp.dial){NativeApp.dial(bank.phone);return;}
 bankOpenUrl('tel:'+bank.phone);
}
function bankOpenWebsite(){
 const bank=bankSelected();
 if(bank&&bank.website)bankOpenUrl(bank.website);
}
function initializeBankContacts(){
 renderBankDirectory();
 $('bankSelect').addEventListener('change',updateBankMessage);
 ['bankAccount','bankOwner','bankRequestType'].forEach(id=>{
  $(id).addEventListener('input',updateBankMessage);
  $(id).addEventListener('change',updateBankMessage);
 });
 $('bankTableRows').addEventListener('click',event=>{
  const button=event.target.closest('[data-bank-pick]');
  if(button)selectBank(button.getAttribute('data-bank-pick'));
 });
 $('bankSendWhatsapp').addEventListener('click',bankSendWhatsApp);
 $('bankSendSms').addEventListener('click',bankSendSms);
 $('bankSendEmail').addEventListener('click',bankSendEmail);
 $('bankCall').addEventListener('click',bankCall);
 $('bankWebsite').addEventListener('click',bankOpenWebsite);
 updateBankMessage();
}
'''
html = replace_once(html, "function contactText(){", bank_js + "\nfunction contactText(){", "V28 bank directory JavaScript")
# Initialize only once at page load; do not bind any bank field to local data storage.
initializer_anchor = "fillSelects();"
initializer_index = html.rfind(initializer_anchor)
if initializer_index < 0:
    raise SystemExit("Could not locate the final application initialization call.")
html = html[:initializer_index] + initializer_anchor + "\\ninitializeBankContacts();" + html[initializer_index + len(initializer_anchor):]


# Java navigation: add the fifth bankSection route.
nav_anchor = '            else if (path.contains("contact")) section = "contactSection";'
java = replace_once(
    java,
    nav_anchor,
    nav_anchor + '\n            else if (path.contains("banks")) section = "bankSection";',
    "V28 native bank navigation route",
)

# Add safe system composers: they open a draft for review and never send automatically.
sms_helper = r'''    private void composeSms(String number, String message) {
        try {
            String recipient = number == null ? "" : number.replaceAll("[^0-9+]", "");
            if (recipient.length() < 7 || message == null || message.trim().isEmpty()) {
                toast("د SMS شمېره یا پیغام سم نه دی.");
                return;
            }
            Intent intent = new Intent(Intent.ACTION_SENDTO, Uri.parse("smsto:" + recipient));
            intent.putExtra("sms_body", message);
            startActivity(Intent.createChooser(intent, "د SMS پیغام وګورئ او واستوئ"));
        } catch (Exception error) {
            toast("د SMS اپ پرانیستل نه شول: " + error.getMessage());
        }
    }

    private void composeEmail(String address, String subject, String message) {
        try {
            String recipient = address == null ? "" : address.trim();
            if (!recipient.matches("^[A-Za-z0-9._%+\\-]+@[A-Za-z0-9.\\-]+\\.[A-Za-z]{2,}$")
                    || message == null || message.trim().isEmpty()) {
                toast("د ایمیل پته یا پیغام سم نه دی.");
                return;
            }
            Intent intent = new Intent(Intent.ACTION_SENDTO, Uri.fromParts("mailto", recipient, null));
            intent.putExtra(Intent.EXTRA_SUBJECT, subject == null ? "" : subject);
            intent.putExtra(Intent.EXTRA_TEXT, message);
            startActivity(Intent.createChooser(intent, "د ایمیل متن وګورئ او واستوئ"));
        } catch (Exception error) {
            toast("د ایمیل اپ پرانیستل نه شول: " + error.getMessage());
        }
    }

'''
dial_anchor = "    private void dial(String number) {"
if java.count(dial_anchor) != 1:
    raise SystemExit("Could not locate native dial method for bank message composers.")
java = java.replace(dial_anchor, sms_helper + dial_anchor, 1)

open_url_bridge = '''        @JavascriptInterface
        public void openUrl(String url) {
            runOnUiThread(() -> openExternal(url));
        }'''
bank_bridge = '''        @JavascriptInterface
        public void composeSms(String number, String message) {
            runOnUiThread(() -> MainActivity.this.composeSms(number, message));
        }

        @JavascriptInterface
        public void composeEmail(String address, String subject, String message) {
            runOnUiThread(() -> MainActivity.this.composeEmail(address, subject, message));
        }

'''
java = replace_once(java, open_url_bridge, open_url_bridge + "\n\n" + bank_bridge, "V28 native SMS and email bridge")

# Build a distinct package because each CI build uses a temporary debug signing key.
gradle = replace_once(
    gradle,
    "applicationId 'com.hafz.offlinefinance.v27'",
    "applicationId 'com.hafz.offlinefinance.v28'",
    "V28 application ID",
)
gradle = replace_once(gradle, "versionCode 27", "versionCode 28", "V28 version code")
gradle = replace_once(gradle, "versionName '2.7'", "versionName '2.8'", "V28 version name")

# Final structural assertions catch duplicate sections, unsafe hidden persistence and missing actions.
for required in (
    'data-section="bankSection"',
    'id="bankSection"',
    'id="bankSelect"',
    'id="bankAccount"',
    'id="bankMessage"',
    'id="bankTableRows"',
    "initializeBankContacts();",
    "function bankSendWhatsApp()",
    "function bankSendSms()",
    "function bankSendEmail()",
    "function bankCall()",
    "function bankOpenWebsite()",
):
    if required not in html:
        raise SystemExit("Finance V28 bank interface missing: " + required)

if html.count('id="bankSection"') != 1:
    raise SystemExit("Bank section was inserted more than once.")
if re.search(r"bindData\(['\"]bank(?:Select|Account|Owner|Message)", html):
    raise SystemExit("Bank account data must not be bound to local persistence.")
if "['salarySection','dateSection','contactSection','bankSection','settingsSection']" not in html:
    raise SystemExit("Five-section navigation order was not preserved.")

for required in (
    'public void composeSms(String number, String message)',
    'public void composeEmail(String address, String subject, String message)',
    'Intent.ACTION_SENDTO',
    'private void composeSms(String number, String message)',
    'private void composeEmail(String address, String subject, String message)',
):
    if required not in java:
        raise SystemExit("Native bank communication feature missing: " + required)

if java.count("public void composeSms(String number, String message)") != 1:
    raise SystemExit("Duplicate SMS bridge method.")
if java.count("public void composeEmail(String address, String subject, String message)") != 1:
    raise SystemExit("Duplicate email bridge method.")

html_path.write_text(html, encoding="utf-8")
java_path.write_text(java, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("PASS: added fifth bank tab, 11 bank directory, ephemeral account-number request form, and SMS/email/WhatsApp/call/site composers.")
print("PASS: account number is not bound to app local storage; all sends remain user-confirmed in the selected messaging app.")
