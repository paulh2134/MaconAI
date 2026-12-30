import { $, ago, el, loadNews } from "./common.js";

loadNews().then(({ updated, sources }) => {
  $("outlets").append(el("table", {}, el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "Outlet"), el("th", { scope: "col", class: "num" }, "Stories now"), el("th", { scope: "col", class: "num" }, "Last check"))),
    el("tbody", {}, sources.map((s) => el("tr", {}, el("td", {}, s.name), el("td", { class: "num" }, s.stories || "None local or recent"), el("td", { class: "num" }, s.ok ? ago(updated) : "Couldn't be read"))))));
}).catch(() => {});
