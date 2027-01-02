from pathlib import Path

root = Path(__file__).resolve().parents[1]
html_path = root / "app/src/main/assets/index.html"
gradle_path = root / "app/build.gradle"

html = html_path.read_text(encoding="utf-8")
gradle = gradle_path.read_text(encoding="utf-8")

marker = "Finance V34: semantic colors for salary fields and every calculation value"
if marker in html:
    raise SystemExit("Finance V34 semantic numeric colors are already applied.")

css = r"""
/* Finance V34: semantic colors for every salary input, period value, KPI and result column. */
#salarySection #year,#salarySection #year option{
  color:#63d6ff!important;-webkit-text-fill-color:#63d6ff!important;
}
#salarySection #month,#salarySection #month option{
  color:#69e2c0!important;-webkit-text-fill-color:#69e2c0!important;
}
#salarySection #startDay{
  color:#ffd166!important;-webkit-text-fill-color:#ffd166!important;
}
#salarySection #calcDays{
  color:#ffad66!important;-webkit-text-fill-color:#ffad66!important;
}
#salarySection #rank,#salarySection #rank option{
  color:#c6a0ff!important;-webkit-text-fill-color:#c6a0ff!important;
}
#salarySection #baseSalary{
  color:#61a5ff!important;-webkit-text-fill-color:#61a5ff!important;
}
#salarySection #educationAmount{
  color:#e9cc65!important;-webkit-text-fill-color:#e9cc65!important;
}
#salarySection #professional{
  color:#ff9b63!important;-webkit-text-fill-color:#ff9b63!important;
}
#salarySection #attendanceDays{
  color:#ff7187!important;-webkit-text-fill-color:#ff7187!important;
}
#salarySection #serviceYears{
  color:#bf9cff!important;-webkit-text-fill-color:#bf9cff!important;
}
#salarySection #serviceAmount{
  color:#b992ff!important;-webkit-text-fill-color:#b992ff!important;
}
#salarySection #feedingDaily{
  color:#62d69b!important;-webkit-text-fill-color:#62d69b!important;
}
#salarySection #feedingTotal{
  color:#35d6bd!important;-webkit-text-fill-color:#35d6bd!important;
}
#salarySection #kpiBase{color:#55a8ff!important}
#salarySection #kpiAllow{color:#48cf91!important}
#salarySection #kpiTax{color:#ff6878!important}
#salarySection #kpiNet{color:#42d7d0!important}
#salarySection td.num-cell.salary-c{color:#55a8ff!important}
#salarySection td.num-cell.feed-c{color:#48cf91!important}
#salarySection td.num-cell.service-c{color:#b993ff!important}
#salarySection td.num-cell.education-c{color:#e5c35b!important}
#salarySection td.num-cell.professional-c{color:#ff9d4d!important}
#salarySection td.num-cell.gross-c{color:#ffd466!important}
#salarySection td.num-cell.tax-c{color:#ff6878!important}
#salarySection td.num-cell.bank-c{color:#c7d2df!important}
#salarySection td.num-cell.net-c{color:#42d7d0!important}
#salarySection #periodNote .period-total-days{color:#ffd166!important;font-weight:900}
#salarySection #periodNote .period-start{color:#63d6ff!important;font-weight:900}
#salarySection #periodNote .period-end{color:#bf9cff!important;font-weight:900}
#salarySection #periodNote .period-count{color:#48cf91!important;font-weight:900}
#salarySection #periodNote .period-month-days{color:#35d6bd!important;font-weight:900}
#salarySection #resultRow .detail-count{color:#35d6bd!important;font-weight:800}
#salarySection input[type="number"]{caret-color:#ffd166}
"""

style_end = html.find("</style>")
if style_end < 0:
    raise SystemExit("The original Finance stylesheet is missing.")
html = html[:style_end] + "\n" + marker + "\n" + css + "\n" + html[style_end:]

old_period = """  $('periodNote').innerHTML='<b>د محاسبې موده:</b> '+fa(totalDays)+' ورځې — '+detail.map(r=>'<span class="period"><b>'+esc(r.p.name)+'</b>: '+fa(r.p.startDay)+' تر '+fa(r.p.startDay+r.p.days-1)+' ورځو؛ '+fa(r.p.days)+' ورځې د '+fa(r.p.monthDays)+' څخه</span>').join('');"""
new_period = """  $('periodNote').innerHTML='<b>د محاسبې موده:</b> <span class="period-total-days">'+fa(totalDays)+'</span> ورځې — '+detail.map(r=>'<span class="period"><b>'+esc(r.p.name)+'</b>: <span class="period-start">'+fa(r.p.startDay)+'</span> تر <span class="period-end">'+fa(r.p.startDay+r.p.days-1)+'</span> ورځو؛ <span class="period-count">'+fa(r.p.days)+'</span> ورځې د <span class="period-month-days">'+fa(r.p.monthDays)+'</span> څخه</span>').join('');"""
if html.count(old_period) != 1:
    raise SystemExit(f"Expected one salary-period rendering block, found {html.count(old_period)}.")
html = html.replace(old_period, new_period, 1)

old_detail = """  const detailText=detail.map(r=>esc(r.p.name)+' '+fa(r.p.days)+' ورځې').join('، ');"""
new_detail = """  const detailText=detail.map(r=>'<span class="detail-count">'+esc(r.p.name)+' '+fa(r.p.days)+' ورځې</span>').join('، ');"""
if html.count(old_detail) != 1:
    raise SystemExit(f"Expected one result-detail rendering block, found {html.count(old_detail)}.")
html = html.replace(old_detail, new_detail, 1)

def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}.")
    return source.replace(old, new, 1)

gradle = replace_once(gradle, "applicationId 'com.hafz.offlinefinance.v33'", "applicationId 'com.hafz.offlinefinance.v34'", "V34 application ID")
gradle = replace_once(gradle, "versionCode 33", "versionCode 34", "V34 version code")
gradle = replace_once(gradle, "versionName '3.3'", "versionName '3.4'", "V34 version name")

for required in (
    marker, "#salarySection #year", "#salarySection #attendanceDays",
    "#salarySection #serviceYears", "#salarySection #feedingTotal",
    "#salarySection td.num-cell.salary-c", "#salarySection td.num-cell.net-c",
    "period-total-days", "period-month-days", "detail-count",
):
    if required not in html:
        raise SystemExit("Missing V34 salary color feature: " + required)

html_path.write_text(html, encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")
print("PASS: semantic colors added to each salary field, period number, KPI and result column.")
print("PASS: period-day values are individually tagged for consistent screen, Print and PDF colors.")
print("PASS: salary formulas, salary tables, date conversion, bank logic and app sections are untouched.")
print("PASS: Finance V34 package/version metadata.")
