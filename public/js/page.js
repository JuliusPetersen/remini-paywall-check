import { lineChart, starBars } from "./charts.js";
import { compare } from "./model.js";

const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

async function charts() {
  const host = document.getElementById("chart-mix");
  let d;
  try {
    d = await (await fetch("data.json")).json();
  } catch {
    host.insertAdjacentHTML("beforeend", "<p class='note'>The chart could not load. The table below has the same numbers.</p>");
    return;
  }
  starBars(document.getElementById("bars-before"), d.stars.before, "before");
  starBars(document.getElementById("bars-after"), d.stars.after, "after");
  const sep = d.months.indexOf("Sep 26");
  lineChart(host, {
    labels: d.months,
    yMax: 0.6,
    yTicks: [0, 0.2, 0.4, 0.6],
    marks: sep >= 0 ? [{ i: sep, label: "Paywall reports start" }] : [],
    series: [
      { name: "Forced payment", color: css("--series-1"), values: d.series.forced_pay },
      { name: "Ads", color: css("--series-2"), values: d.series.ads },
      { name: "Image quality", color: css("--series-3"), values: d.series.quality },
    ],
  }).setAttribute("aria-label", "Line chart of the share of critical reviews by main complaint per month. Forced payment stays between about 1% and 12% until August 2026 and rises to about 23% in October and November.");
}

function calculator() {
  const form = document.getElementById("calc");
  const pct = new Set(["convFree", "installLoss", "extraRefundShare"]);
  const money = (x) => "$" + x.toFixed(2);
  const run = () => {
    const input = {};
    for (const el of form.elements) {
      if (!el.name) continue;
      const raw = el.value.trim().replace(",", ".");
      const n = raw === "" ? NaN : Number(raw);
      input[el.name] = pct.has(el.name) ? n / 100 : n;
    }
    const err = document.getElementById("o-err");
    try {
      const r = compare(input);
      err.textContent = "";
      document.getElementById("o-be-ad").textContent = r.breakEvenAd > 0 ? money(r.breakEvenAd) : "$0.00 (the free path already wins)";
      document.getElementById("o-be-loss").textContent = Math.round(r.breakEvenInstallLoss * 100) + "%";
      document.getElementById("o-loss-lead").textContent = input.adRevPerFreeInstall > 0 ? "With this ad revenue" : "Without ad revenue";
      document.getElementById("o-diff").textContent =
        `With these numbers the paywall earns ${money(r.hard)} per install and the free path ${money(r.free)}, ` +
        (r.diff >= 0 ? `${money(r.diff)} more for the paywall.` : `${money(-r.diff)} more for the free path.`);
    } catch (e) {
      const field = form.elements[(e.message.match(/^\w+/) || [""])[0]];
      const name = field ? field.parentElement.firstChild.textContent.trim() : "One field";
      err.textContent = `${name}: ${pct.has(field?.name) ? "enter a share from 0 to 99" : "enter an amount of 0 or more"}.`;
    }
  };
  form.addEventListener("input", run);
  form.addEventListener("submit", (e) => e.preventDefault());
  run();
}

charts();
calculator();
