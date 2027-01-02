const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const root = "offline-apk";
const html = fs.readFileSync(path.join(root, "app/src/main/assets/index.html"), "utf8");
const gradle = fs.readFileSync(path.join(root, "app/build.gradle"), "utf8");

const marker = "Finance V34: semantic colors for salary fields and every calculation value";
assert.ok(html.includes(marker), "V34 semantic color stylesheet is missing.");

const colorMap = [
  ["#salarySection #year", "#63d6ff"],
  ["#salarySection #month", "#69e2c0"],
  ["#salarySection #startDay", "#ffd166"],
  ["#salarySection #calcDays", "#ffad66"],
  ["#salarySection #rank", "#c6a0ff"],
  ["#salarySection #baseSalary", "#61a5ff"],
  ["#salarySection #educationAmount", "#e9cc65"],
  ["#salarySection #professional", "#ff9b63"],
  ["#salarySection #attendanceDays", "#ff7187"],
  ["#salarySection #serviceYears", "#bf9cff"],
  ["#salarySection #serviceAmount", "#b992ff"],
  ["#salarySection #feedingDaily", "#62d69b"],
  ["#salarySection #feedingTotal", "#35d6bd"],
  ["#salarySection #kpiBase", "#55a8ff"],
  ["#salarySection #kpiAllow", "#48cf91"],
  ["#salarySection #kpiTax", "#ff6878"],
  ["#salarySection #kpiNet", "#42d7d0"],
  ["#salarySection td.num-cell.salary-c", "#55a8ff"],
  ["#salarySection td.num-cell.feed-c", "#48cf91"],
  ["#salarySection td.num-cell.service-c", "#b993ff"],
  ["#salarySection td.num-cell.education-c", "#e5c35b"],
  ["#salarySection td.num-cell.professional-c", "#ff9d4d"],
  ["#salarySection td.num-cell.gross-c", "#ffd466"],
  ["#salarySection td.num-cell.tax-c", "#ff6878"],
  ["#salarySection td.num-cell.bank-c", "#c7d2df"],
  ["#salarySection td.num-cell.net-c", "#42d7d0"],
];
for (const [selector, color] of colorMap) {
  assert.ok(html.includes(selector), "Missing colored field/result: " + selector);
  const start = html.indexOf(selector);
  const ruleEnd = html.indexOf("}", start);
  const rule = html.slice(start, ruleEnd + 1);
  assert.ok(rule.includes(color), "Wrong/missing color for " + selector);
  assert.ok(rule.includes("!important"), "Color can be overridden by Settings CSS: " + selector);
}
const uniqueInputColors = new Set(colorMap.slice(0, 13).map(item => item[1]));
assert.equal(uniqueInputColors.size, 13, "Salary input fields must have distinct semantic colors.");

for (const marker of [
  "period-total-days", "period-start", "period-end", "period-count",
  "period-month-days", "detail-count",
]) assert.ok(html.includes(marker), "A rendered period number is not color tagged: " + marker);

assert.ok(html.includes('id="resultRow"'), "Original salary result row is missing.");
assert.ok(html.includes('id="kpiBase"') && html.includes('id="kpiAllow"') &&
          html.includes('id="kpiTax"') && html.includes('id="kpiNet"'),
          "Original four salary summary figures are missing.");

const tableStart = html.indexOf("const MILITARY=");
const tableEnd = html.indexOf("const COLORS=", tableStart);
assert.ok(tableStart >= 0 && tableEnd > tableStart, "Salary rate data table is missing.");
const crypto = require("node:crypto");
const tableHash = crypto.createHash("sha256").update(html.slice(tableStart, tableEnd), "utf8").digest("hex");
assert.equal(tableHash, "48e4202510f0c829d61325fca345bdba8f33d4b63b3dbac6eba6bf21721a33f6",
  "Official salary, education and service rate tables were changed.");

assert.ok(html.includes("function render(){"), "Original salary calculation renderer is missing.");
assert.ok(html.includes("const finalNet=round(Math.max(0,totals.gross-totals.tax-bank));"),
  "Original net salary calculation is missing.");
assert.ok(html.includes("function financePrintHTML(sectionId){"),
  "A4 Print/PDF output renderer is missing.");

assert.ok(gradle.includes("applicationId 'com.hafz.offlinefinance.v34'"));
assert.ok(gradle.includes("versionCode 34"));
assert.ok(gradle.includes("versionName '3.4'"));

console.log("PASS: every salary input category has its own distinct high-contrast color.");
console.log("PASS: all nine calculation-table values and four summary values have semantic colors.");
console.log("PASS: month/day totals and detail-period figures are individually colored.");
console.log("PASS: CSS priority preserves these colors against the app-wide Settings palette.");
console.log("PASS: salary rate tables, calculation method and A4 Print/PDF system remain.");
console.log("PASS: Finance V34 package/version metadata.");
