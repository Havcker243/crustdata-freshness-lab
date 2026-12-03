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
