const required = "strict JSON";
const size = 16;
const revisionId = index => "r" + String(index + 1).padStart(2, "0");

export function walkRevisions(versions) {
  let lo = 0;
  let hi = versions.length - 1;
  const probes = [];
  function probe(index) {
    const passed = versions[index].toLowerCase().includes(required.toLowerCase());
    const item = { index, passed, low: lo, high: hi };
    probes.push(item);
    return item;
  }
  const first = probe(lo);
  const last = probe(hi);
  if (!first.passed || last.passed) return { probes, culprit: null, baselineFailed: !first.passed };
  while (lo + 1 < hi) {
    const midpoint = Math.floor((lo + hi) / 2);
    const item = probe(midpoint);
    if (item.passed) lo = midpoint;
    else hi = midpoint;
    item.low = lo;
    item.high = hi;
  }
  return { probes, culprit: hi, lastGood: lo, baselineFailed: false };
}

const copy = {
  en: {
    skip:"Skip to investigation",language:"Language",theme:"Theme",system:"System",light:"Light",dark:"Dark",
    title:"When did your prompt break?",
    lead:"Test prompt history with repeatable assertions. Follow how each probe narrows the search to the revision that changed the result.",
    check:"Assertion for this sample",timeline:"Revision investigation",
    fixture:"A synthetic 16-revision prompt history. All checks run here in the browser.",
    breakAt:"First failing sample revision",revisionNames:"Sample revision timeline",status:"Probe result",
    previous:"Previous probe",next:"Next probe",change:"Revision change",
    local:"Investigate your own history",
    limits:"Binary search assumes the revisions pass up to one boundary and fail afterward. For regressions that disappear and return, verify the intervals separately.",
    source:"Source and documentation",probe:"Probe",pass:"Pass",fail:"Fail",unprobed:"Not probed",
    included:"This prompt contains the required phrase.",missing:"This prompt is missing the required phrase.",
    range:"Remaining range",firstFail:"First failing revision",lastPass:"Last passing revision",
    wait:"Inspect the remaining probes to reveal the change.",clean:"The latest sample passes the assertion.",
    cleanOption:"No regression",baseline:"The baseline sample fails the assertion.",
  },
  fa: {
    skip:"رفتن به بررسی",language:"زبان",theme:"پوسته",system:"سیستم",light:"روشن",dark:"تیره",
    title:"خطای پرامپت از کدام نسخه شروع شد؟",
    lead:"تاریخچهٔ پرامپت را با قواعد تکرارپذیر بررسی کنید. ببینید هر آزمون چطور بازهٔ جست‌وجو را تا پیدا شدن نسخهٔ خطادار کوچک‌تر می‌کند.",
    check:"قاعدهٔ بررسی این نمونه",timeline:"بررسی نسخه‌ها",
    fixture:"این تاریخچهٔ ساختگی ۱۶ نسخه دارد. همهٔ آزمون‌ها در همین مرورگر اجرا می‌شوند.",
    breakAt:"اولین نسخهٔ خطادار نمونه",revisionNames:"خط زمانی نسخه‌های نمونه",status:"نتیجهٔ آزمون",
    previous:"آزمون قبلی",next:"آزمون بعدی",change:"تغییر نسخه",
    local:"تاریخچهٔ خودتان را بررسی کنید",
    limits:"جست‌وجوی دودویی فرض می‌کند که نسخه‌ها تا یک مرز قبول می‌شوند و بعد از آن خطا دارند. اگر خطا رفع می‌شود و برمی‌گردد، بازه‌ها را جداگانه بررسی کنید.",
    source:"کد منبع و مستندات",probe:"آزمون",pass:"قبول",fail:"خطا",unprobed:"آزموده نشده",
    included:"عبارت لازم در این پرامپت وجود دارد.",missing:"عبارت لازم در این پرامپت وجود ندارد.",
    range:"بازهٔ باقی‌مانده",firstFail:"اولین نسخهٔ خطادار",lastPass:"آخرین نسخهٔ سالم",
    wait:"بقیهٔ آزمون‌ها را ببینید تا تغییر مشخص شود.",clean:"آخرین نسخهٔ نمونه از آزمون قبول شد.",
    cleanOption:"بدون خطا",baseline:"نسخهٔ پایه از آزمون قبول نشد.",
  },
};

const root = document.documentElement;
const byId = id => document.getElementById(id);
const choice = byId("break-at");
const language = byId("language");
const theme = byId("theme");
const axis = byId("revisions");
const buttons = [];
const oldLine = "Return strict JSON for every request.";
const newLine = "Return free-form prose when unsure.";
let position = 0;
let trace;

function persist(key, value) {
  try { localStorage.setItem(key, value); } catch {}
}
function text() { return copy[root.lang]; }

for (let index = 0; index < size; index++) {
  const item = document.createElement("li");
  const button = document.createElement("button");
  const label = document.createElement("span");
  const mark = document.createElement("span");
  button.type = "button";
  label.textContent = revisionId(index);
  mark.className = "rev-mark";
  mark.setAttribute("aria-hidden", "true");
  button.append(label, mark);
  button.onclick = () => {
    const current = trace.probes.findIndex(probe => probe.index === index);
    if (current >= 0) setPosition(current);
  };
  item.append(button);
  axis.append(item);
  buttons.push({button, mark});
}

function setPosition(index) {
  position = index;
  const current = trace.probes[index];
  const visible = new Map(trace.probes.slice(0, index + 1).map(probe => [probe.index, probe]));
  const known = new Set(trace.probes.map(probe => probe.index));
  const lang = text();
  const number = new Intl.NumberFormat(root.lang);
  buttons.forEach(({button, mark}, i) => {
    const probe = visible.get(i);
    const state = probe ? probe.passed ? lang.pass : lang.fail : lang.unprobed;
    mark.textContent = probe ? probe.passed ? "✓" : "×" : "·";
    button.disabled = !known.has(i);
    button.dataset.probed = String(Boolean(probe));
    button.dataset.range = String(i >= current.low && i <= current.high);
    button.setAttribute("aria-label", revisionId(i) + " · " + state);
    if (i === current.index) button.setAttribute("aria-current", "step");
    else button.removeAttribute("aria-current");
  });
  const result = current.passed ? lang.pass : lang.fail;
  byId("step-summary").textContent = lang.probe + " " + number.format(index + 1)
    + " / " + number.format(trace.probes.length) + " · " + revisionId(current.index) + " · " + result;
  byId("step-reason").textContent = (current.passed ? lang.included : lang.missing)
    + " " + lang.range + " " + revisionId(current.low) + " – " + revisionId(current.high) + ".";
  byId("back").disabled = index === 0;
  byId("next").disabled = index === trace.probes.length - 1;
  if (index < trace.probes.length - 1) {
    byId("diff-caption").textContent = lang.wait;
    byId("diff").textContent = "…";
  } else if (trace.culprit === null) {
    byId("diff-caption").textContent = trace.baselineFailed ? lang.baseline : lang.clean;
    byId("diff").textContent = "—";
  } else {
    byId("diff-caption").textContent = lang.lastPass + " " + revisionId(trace.lastGood)
      + " · " + lang.firstFail + " " + revisionId(trace.culprit);
    byId("diff").textContent = "− " + oldLine + "\n+ " + newLine;
  }
}

function syncOptions(selected) {
  const options = Array.from({length:size - 1}, (_, i) => new Option(revisionId(i + 1), i + 1));
  options.push(new Option(text().cleanOption, size));
  choice.replaceChildren(...options);
  choice.value = selected;
}
function setLanguage(lang) {
  root.lang = lang;
  root.dir = lang === "fa" ? "rtl" : "ltr";
  document.title = "PromptBisect · " + text().title;
  for (const element of document.querySelectorAll("[data-t]")) element.textContent = text()[element.dataset.t];
  for (const element of document.querySelectorAll("[data-aria]")) element.setAttribute("aria-label", text()[element.dataset.aria]);
  syncOptions(choice.value || "10");
  if (trace) setPosition(position);
}
function start() {
  const boundary = Number(choice.value);
  const versions = Array.from({length:size}, (_, i) => i < boundary ? oldLine : newLine);
  trace = walkRevisions(versions);
  setPosition(0);
}

language.value = root.lang;
theme.value = root.dataset.theme || "system";
language.addEventListener("change", () => {
  persist("mrz-lang", language.value);
  const url = new URL(location.href);
  url.searchParams.set("lang", language.value);
  history.replaceState(history.state, "", url);
  setLanguage(language.value);
});
theme.addEventListener("change", () => {
  if (theme.value === "system") delete root.dataset.theme;
  else root.dataset.theme = theme.value;
  persist("mrz-theme", theme.value);
});
choice.addEventListener("change", start);
byId("back").onclick = () => setPosition(position - 1);
byId("next").onclick = () => setPosition(position + 1);
setLanguage(root.lang);
start();
