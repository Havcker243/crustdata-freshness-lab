"use strict";

const DAY_MS = 86_400_000;
const states = {
  unchecked: "Not checked",
  unmatched: "Profile missing",
  employer: "Employer incorrect or missing",
  title: "Employer correct · title incorrect or missing",
  match: "Employer and title correct",
};
const form = document.querySelector("#benchmark");
const eventSelect = document.querySelector("#event");
const snapshots = document.querySelector("#snapshots");
const inputSource = document.querySelector("#input-source");
const message = document.querySelector("#bench-message");
const results = document.querySelector("#bench-results");
const exportButton = document.querySelector("#export-results");
let synthetic = false;
let latestReport;

function dateOffset(date, days) {
  return new Date(Date.parse(date) + days * DAY_MS).toISOString().slice(0, 10);
}

function invalidateResult() {
  latestReport = undefined;
  results.hidden = true;
  exportButton.hidden = true;
  message.textContent = "";
}

function addRow(date = "", a = "unchecked", b = "unchecked") {
  const row = snapshots.insertRow();
  const dateInput = document.createElement("input");
  dateInput.type = "date";
  dateInput.value = date;
  dateInput.required = true;
  dateInput.setAttribute("aria-label", "Snapshot date");
  row.insertCell().append(dateInput);
  for (const [provider, state] of [["A", a], ["B", b]]) {
    const select = document.createElement("select");
    select.setAttribute("aria-label", "Provider " + provider + " observation");
    for (const [value, label] of Object.entries(states)) select.add(new Option(label, value));
    select.value = state;
    row.insertCell().append(select);
  }
  const remove = document.createElement("button");
  remove.type = "button";
  remove.className = "secondary";
  remove.textContent = "Remove";
  remove.addEventListener("click", () => {
    row.remove();
    invalidateResult();
  });
  row.insertCell().append(remove);
  return dateInput;
}

function summarize(rows, provider, effectiveDate) {
  const early = rows.filter(row => row.date < effectiveDate && row[provider] === "match");
  const checks = rows.filter(row => row.date >= effectiveDate && row[provider] !== "unchecked");
  const first = checks.find(row => row[provider] === "match");
  const prior = first ? checks.filter(row => row.date < first.date).at(-1) : undefined;
  const latest = checks.at(-1);
  return {
    first_observed_date: first?.date ?? null,
    last_prior_nonmatch_date: prior?.date ?? null,
    first_observed_lag_days: first ? (Date.parse(first.date) - Date.parse(effectiveDate)) / DAY_MS : null,
    early_match_dates: early.map(row => row.date),
    latest_snapshot_date: latest?.date ?? null,
    latest_snapshot_state: latest?.[provider] ?? "unchecked",
  };
}

function appendText(parent, tag, value) {
  const element = document.createElement(tag);
  element.textContent = value;
  parent.append(element);
}

function renderReport(report) {
  results.replaceChildren();
  for (const [provider, result] of Object.entries(report.providers)) {
    const card = document.createElement("article");
    appendText(card, "h3", "Provider " + provider);
    appendText(card, "strong", result.latest_snapshot_date
      ? states[result.latest_snapshot_state] + " on " + result.latest_snapshot_date
      : "No post-event checks");
    if (result.first_observed_date) {
      appendText(card, "p", "First seen on " + result.first_observed_date +
        ", " + result.first_observed_lag_days + " days after the effective date.");
      if (result.last_prior_nonmatch_date) {
        appendText(card, "p", "Last checked without a correct match on " + result.last_prior_nonmatch_date + ".");
      }
    } else if (result.latest_snapshot_date) {
      appendText(card, "p", "A correct current role was not observed by the latest check.");
    }
    if (result.early_match_dates.length) {
      appendText(card, "p", "Marked current before the effective date: " + result.early_match_dates.join(", ") + ".");
    }
    results.append(card);
  }
  results.hidden = false;
  exportButton.hidden = false;
}

document.querySelector("#add-snapshot").addEventListener("click", () => {
  addRow().focus();
  invalidateResult();
});
document.querySelector("#sample").addEventListener("click", () => {
  synthetic = true;
  inputSource.textContent = "Synthetic example · Both providers are fictional. Reset the event to enter your own observations.";
  snapshots.replaceChildren();
  const date = eventSelect.value;
  addRow(dateOffset(date, -1), "employer", "match");
  addRow(dateOffset(date, 2), "title", "unmatched");
  addRow(dateOffset(date, 5), "match", "employer");
  addRow(dateOffset(date, 9), "match", "title");
  form.requestSubmit();
});
eventSelect.addEventListener("change", () => {
  synthetic = false;
  inputSource.textContent = "User-entered observations";
  snapshots.replaceChildren();
  addRow(eventSelect.value);
});
form.addEventListener("input", invalidateResult);
form.addEventListener("submit", submission => {
  submission.preventDefault();
  invalidateResult();
  const rows = Array.from(snapshots.rows, row => {
    const [a, b] = row.querySelectorAll("select");
    return { date: row.querySelector("input").value, A: a.value, B: b.value };
  }).sort((a, b) => a.date.localeCompare(b.date));
  if (!rows.length || rows.every(row => row.A === "unchecked" && row.B === "unchecked")) {
    message.textContent = "Enter an observation or load the synthetic example.";
    return;
  }
  if (new Set(rows.map(row => row.date)).size !== rows.length) {
    message.textContent = "Put both observations for a date on the same row.";
    return;
  }
  latestReport = {
    evidence_type: synthetic ? "synthetic" : "user-entered",
    event: eventSelect.selectedOptions[0].textContent,
    effective_date: eventSelect.value,
    snapshots: rows,
    providers: { A: summarize(rows, "A", eventSelect.value), B: summarize(rows, "B", eventSelect.value) },
  };
  message.textContent = synthetic ? "Comparison complete · Synthetic observations" : "Comparison complete · User-entered observations";
  renderReport(latestReport);
});
exportButton.addEventListener("click", () => {
  if (!latestReport) return;
  const url = URL.createObjectURL(new Blob([JSON.stringify(latestReport, null, 2)], { type: "application/json" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "freshness-comparison.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
addRow(eventSelect.value);

const simSteps = [
  { date: "Nov 29, 2026 · Day −1", a: "previous", b: "early",
    explanation: "Provider B shows the new role before its effective date. Advance to see when each profile first shows a correct current role." },
  { date: "Dec 2, 2026 · Day 2", a: "previous", b: "previous",
    explanation: "Both indexed profiles still show the previous employer, two days after the FedEx role began." },
  { date: "Dec 5, 2026 · Day 5", a: "correct", b: "previous",
    explanation: "Provider A first shows the right employer and title. Provider B still shows the previous role." },
  { date: "Dec 9, 2026 · Day 9", a: "correct", b: "correct",
    explanation: "Both are now correct. Provider A was first observed on day 5 and Provider B on day 9. Its early match did not count as a post-event observation." },
];
const simSlider = document.querySelector("#sim-step");
const simPlay = document.querySelector("#sim-play");
const simNext = document.querySelector("#sim-next");
const simDate = document.querySelector("#sim-date");
const simTruth = document.querySelector("#sim-truth-role");
const simExplanation = document.querySelector("#sim-explanation");
const simGrid = document.querySelector("#sim-cards");
const simCards = [document.querySelector("#sim-a"), document.querySelector("#sim-b")];
const simLog = document.querySelector("#sim-log");
const simCorrectCount = document.querySelector("#sim-correct-count");
const simEarlyCount = document.querySelector("#sim-early-count");
const simFirstSeen = [document.querySelector("#sim-first-a"), document.querySelector("#sim-first-b")];
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
let simTimer;

function updateReadout(index) {
  const visible = simSteps.slice(0, index + 1);
  const counts = [
    [simCorrectCount, Number(visible.at(-1).a === "correct") + Number(visible.at(-1).b === "correct")],
    [simEarlyCount, visible.reduce((sum, step) => sum + Number(step.a === "early") + Number(step.b === "early"), 0)],
  ];
  for (const [element, count] of counts) {
    if (element.textContent === String(count)) continue;
    element.textContent = count;
    if (!reducedMotion.matches) {
      element.animate([{ opacity: 0.45, transform: "translateY(5px)" }, { opacity: 1, transform: "none" }], 260);
    }
  }
  for (const [i, key] of ["a", "b"].entries()) {
    const first = visible.find(step => step[key] === "correct");
    simFirstSeen[i].textContent = first ? first.date.split(" · Day ")[1] + " days" : "—";
  }
  const latest = document.createElement("li");
  appendText(latest, "strong", visible.at(-1).date);
  const labels = { previous: "Previous role", early: "Early current-role flag", correct: "Matches filing" };
  appendText(latest, "span", "A: " + labels[visible.at(-1).a] + " · B: " + labels[visible.at(-1).b]);
  while (simLog.children.length > index + 1) simLog.lastElementChild.remove();
  if (simLog.children.length === index + 1) return;
  // Build earlier log entries if the slider jumps over snapshots.
  for (const step of visible.slice(simLog.children.length, -1)) {
    const item = document.createElement("li");
    appendText(item, "strong", step.date);
    appendText(item, "span", "A: " + labels[step.a] + " · B: " + labels[step.b]);
    simLog.append(item);
  }
  simLog.append(latest);
}

function showStep(index) {
  const step = simSteps[index];
  simSlider.value = index;
  simDate.textContent = step.date;
  simTruth.textContent = index === 0 ? "CFO appointment announced" : "Chief Financial Officer";
  simGrid.dataset.a = step.a;
  simGrid.dataset.b = step.b;
  simGrid.dataset.arrival = index === 2 ? "a" : index === 3 ? "b" : "";
  [step.a, step.b].forEach((status, provider) => {
    const card = simCards[provider];
    card.dataset.status = status;
    card.querySelector("h2").textContent = status === "previous" ? "AutoZone" : "FedEx";
    card.querySelector("strong").textContent = {
      previous: index === 0 ? "Previous role still shown" : "Employer missing the change",
      early: "Marked current too early",
      correct: "Employer and title match",
    }[status];
  });
  simExplanation.textContent = step.explanation;
  simNext.disabled = index === simSteps.length - 1;
  updateReadout(index);
}

function stopSimulation() {
  clearInterval(simTimer);
  simTimer = undefined;
  simPlay.textContent = Number(simSlider.value) === simSteps.length - 1
    ? "Replay simulation" : "Play simulation";
}

simSlider.addEventListener("input", () => {
  showStep(Number(simSlider.value));
  stopSimulation();
});
simNext.addEventListener("click", () => {
  showStep(Number(simSlider.value) + 1);
  stopSimulation();
});
simPlay.addEventListener("click", () => {
  if (simTimer !== undefined) {
    stopSimulation();
    return;
  }
  if (Number(simSlider.value) === simSteps.length - 1) showStep(0);
  else showStep(Number(simSlider.value) + 1);
  if (simNext.disabled) {
    stopSimulation();
    return;
  }
  simPlay.textContent = "Pause simulation";
  simTimer = setInterval(() => {
    showStep(Number(simSlider.value) + 1);
    if (simNext.disabled) stopSimulation();
  }, 1500);
});
showStep(0);
