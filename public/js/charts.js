// Small SVG charts without a library. Text uses ink tokens; colour marks carry identity.
const NS = "http://www.w3.org/2000/svg";
const el = (name, attrs = {}, parent) => {
  const n = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (parent) parent.appendChild(n);
  return n;
};

let tip;
function tooltip() {
  if (!tip) {
    tip = document.createElement("div");
    tip.className = "tip";
    tip.setAttribute("role", "status");
    document.body.appendChild(tip);
  }
  return tip;
}
function showTip(html, x, y) {
  const t = tooltip();
  t.innerHTML = html;
  t.style.opacity = 1;
  const w = t.offsetWidth;
  t.style.left = Math.min(window.innerWidth - w - 8, Math.max(8, x + 12)) + "px";
  t.style.top = y + 14 + "px";
}
function hideTip() { if (tip) tip.style.opacity = 0; }

// Line chart of shares (0..1). series: [{name, color, values: [..]}], labels: x labels.
export function lineChart(host, { labels, series, yMax = 1, yTicks = [0, 0.25, 0.5], fmt = (v) => Math.round(v * 100) + "%", marks = [] }) {
  // draw at the real width so 12px text stays 12px on phones
  const W = Math.max(320, Math.min(900, Math.round(host.clientWidth - 36) || 900));
  const small = W < 600;
  const H = small ? 270 : 310, m = { t: 26, r: small ? 104 : 120, b: 34, l: 40 };
  const every = small ? 4 : 2;
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img" });
  const x = (i) => m.l + (i * (W - m.l - m.r)) / (labels.length - 1);
  const y = (v) => H - m.b - (v / yMax) * (H - m.t - m.b);
  for (const t of yTicks) {
    el("line", { x1: m.l, x2: W - m.r, y1: y(t), y2: y(t), class: "axis", "stroke-dasharray": t ? "2 4" : "" }, svg);
    el("text", { x: m.l - 8, y: y(t) + 4, "text-anchor": "end" }, svg).textContent = fmt(t);
  }
  labels.forEach((lab, i) => {
    const last = labels.length - 1;
    if ((i % every === 0 && last - i >= every) || i === last) el("text", { x: x(i), y: H - 12, "text-anchor": "middle" }, svg).textContent = lab;
  });
  for (const mk of marks) {
    el("line", { x1: x(mk.i), x2: x(mk.i), y1: m.t, y2: H - m.b, stroke: "currentColor", "stroke-opacity": 0.35, "stroke-dasharray": "3 3" }, svg);
    el("text", { x: x(mk.i), y: m.t - 10, class: "lab", "text-anchor": "middle" }, svg).textContent = mk.label;
  }
  const lastY = [];
  for (const s of series) {
    const d = s.values.map((v, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join("");
    el("path", { d, fill: "none", stroke: s.color, "stroke-width": 2, "stroke-linejoin": "round" }, svg);
    s.values.forEach((v, i) => el("circle", { cx: x(i), cy: y(v), r: 3, fill: s.color }, svg));
    lastY.push({ s, y: y(s.values[s.values.length - 1]) });
  }
  // direct labels at the line ends, nudged apart
  lastY.sort((a, b) => a.y - b.y);
  for (let i = 1; i < lastY.length; i++) if (lastY[i].y - lastY[i - 1].y < 16) lastY[i].y = lastY[i - 1].y + 16;
  for (const { s, y: yy } of lastY) el("text", { x: W - m.r + 10, y: yy + 4, class: "lab" }, svg).textContent = s.name;
  // hover: one band per x
  const guide = el("line", { y1: m.t, y2: H - m.b, stroke: "currentColor", "stroke-opacity": 0, "stroke-width": 1 }, svg);
  labels.forEach((lab, i) => {
    const w = (W - m.l - m.r) / (labels.length - 1);
    const r = el("rect", { x: x(i) - w / 2, y: m.t, width: w, height: H - m.t - m.b, fill: "transparent", tabindex: 0 }, svg);
    const html = `<b>${lab}</b><br>` + series.map((s) => `${s.name}: ${fmt(s.values[i])}`).join("<br>");
    const on = (ev) => { guide.setAttribute("x1", x(i)); guide.setAttribute("x2", x(i)); guide.setAttribute("stroke-opacity", 0.4);
      const b = r.getBoundingClientRect(); showTip(html, ev.clientX ?? b.left + b.width / 2, ev.clientY ?? b.top); };
    r.addEventListener("pointermove", on);
    r.addEventListener("focus", on);
    r.addEventListener("pointerleave", () => { guide.setAttribute("stroke-opacity", 0); hideTip(); });
    r.addEventListener("blur", () => { guide.setAttribute("stroke-opacity", 0); hideTip(); });
  });
  host.appendChild(svg);
  return svg;
}

// Five App Store style bars (5 to 1 stars) from shares.
export function starBars(host, shares, cls) {
  const g = document.createElement("div");
  g.className = "bars " + cls;
  [5, 4, 3, 2, 1].forEach((star, i) => {
    const v = shares[i];
    g.insertAdjacentHTML("beforeend",
      `<span class="lbl" aria-hidden="true">${"★".repeat(star)}</span>` +
      `<span class="track" role="img" aria-label="${star} star${star > 1 ? "s" : ""}: ${(v * 100).toFixed(1)} percent"><span class="fill" style="width:${(v * 100).toFixed(1)}%"></span></span>` +
      `<span class="val">${(v * 100).toFixed(1)}%</span>`);
  });
  host.appendChild(g);
}
