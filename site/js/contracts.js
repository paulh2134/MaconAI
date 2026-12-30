import { $, day, el, link, load, matches, number, problem } from "./common.js";

const STATUS = { approved: "Approved", unconfirmed: "Not confirmed", upcoming: "Upcoming vote" };
let contracts = [];

function row(c) {
  return el("tr", {},
    el("td", {}, el("button", { class: "link", title: `Show everything for ${c.vendor}`, onclick: () => { $("q").value = c.vendor; $("type").value = ""; $("status").value = ""; draw(); scrollTo({ top: 0 }); } }, c.vendor)),
    el("td", {}, c.purpose || el("span", { class: "quiet" }, "Change to an earlier agreement or order; see the wording"),
      el("details", {}, el("summary", {}, "Official wording"), el("p", { class: "quiet" }, c.wording))),
    el("td", { class: "num" }, c.amount_label === "not stated in agenda" ? el("span", { class: "quiet" }, "Not stated") : c.amount_label.replace(/^up/, "Up")),
    el("td", {}, el("span", { class: `tag ${c.status}` }, STATUS[c.status]),
      el("p", { class: "quiet" }, day(c.date, { month: "short", day: "numeric", year: "numeric" })),
      el("p", { class: "quiet" }, link(c.agenda_url, "Agenda"), c.minutes_url && [", ", link(c.minutes_url, "minutes")])));
}

function draw() {
  const query = $("q").value.trim(), type = $("type").value, status = $("status").value, sort = $("sort").value;
  const shown = contracts.filter((c) => (!type || c.type === type) && (!status || c.status === status) && matches(`${c.vendor} ${c.purpose} ${c.wording}`, query));
  if (sort === "amount") shown.sort((a, b) => (b.amount ?? -1) - (a.amount ?? -1));
  if (sort === "vendor") shown.sort((a, b) => a.key.localeCompare(b.key) || b.date.localeCompare(a.date));
  const names = new Set(shown.map((c) => c.key)).size;
  const who = type === "company" ? (names === 1 ? "company" : "companies") : names === 1 ? "recipient" : "recipients";
  $("count").textContent = `${number(shown.length)} ${shown.length === 1 ? "item" : "items"} with ${number(names)} ${who}`;
  $("rows").replaceChildren(...(shown.length ? shown.map(row) : [el("tr", {}, el("td", { colspan: 4 }, "Nothing matches. Try a shorter search, or choose Everyone."))]));
}

for (const id of ["q", "type", "status", "sort"]) $(id).addEventListener("input", draw);
load("contracts").then((data) => {
  contracts = data.contracts;
  const asked = new URLSearchParams(location.search).get("q");
  if (asked) { $("q").value = asked; $("type").value = ""; }
  draw();
}).catch(() => problem($("count"), "Contracts"));
