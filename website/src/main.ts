import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Method = "ours" | "massmatch" | "baseline";
interface Trial { trial: number; error_pct: Record<Method, number>; diff_pp: number; discordant: number; correct: Record<Method, string> }
interface Prefs { trial: number }

const PREFS_KEY = "reweight-ticket-prefs";
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

function claim(data: StudyData, id: string): string {
  return data.claims.find((c) => c.id === id)?.text ?? "";
}

function el(tag: string, attrs: Record<string, string | number> = {}): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

function counts(t: Trial) {
  let onlyOurs = 0, onlyControl = 0, bothWrong = 0;
  for (let i = 0; i < t.correct.ours.length; i++) {
    const o = t.correct.ours[i] === "1", m = t.correct.massmatch[i] === "1";
    if (o && !m) onlyOurs++;
    else if (!o && m) onlyControl++;
    else if (!o && !m) bothWrong++;
  }
  return { onlyOurs, onlyControl, bothWrong, total: t.correct.ours.length };
}

function drawChart(trials: Trial[], selected: number): void {
  const host = $("#chart");
  host.replaceChildren();
  const w = 360, rowH = 30, top = 12, left = 64, right = 16, h = top + rowH * trials.length + 34;
  const x = (v: number) => left + (v / 35) * (w - left - right);
  const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, class: "chart-svg", "aria-hidden": "true" });
  for (const tick of [0, 10, 20, 30]) {
    svg.append(el("line", { x1: x(tick), x2: x(tick), y1: top - 4, y2: h - 30, class: "grid" }));
    const label = el("text", { x: x(tick), y: h - 14, class: "tick", "text-anchor": "middle" });
    label.textContent = `${tick}%`;
    svg.append(label);
  }
  trials.forEach((t, i) => {
    const y = top + rowH * i + rowH / 2;
    if (t.trial === selected) svg.append(el("rect", { x: 0, y: y - rowH / 2, width: w, height: rowH, class: "row-sel" }));
    const name = el("text", { x: 4, y: y + 4, class: "row-label" });
    name.textContent = `Trial ${t.trial}`;
    svg.append(name);
    svg.append(el("line", { x1: x(t.error_pct.ours), x2: x(t.error_pct.massmatch), y1: y, y2: y, class: "link" }));
    svg.append(el("circle", { cx: x(t.error_pct.baseline), cy: y, r: 5, class: "dot baseline" }));
    svg.append(el("rect", { x: x(t.error_pct.massmatch) - 5, y: y - 5, width: 10, height: 10, class: "dot massmatch" }));
    svg.append(el("circle", { cx: x(t.error_pct.ours), cy: y, r: 6, class: "dot ours" }));
  });
  host.append(svg);
}

function drawSheet(t: Trial): void {
  const host = $("#sheet");
  host.replaceChildren();
  const cols = 25, size = 12, gap = 2, n = t.correct.ours.length, rows = Math.ceil(n / cols);
  const svg = el("svg", { viewBox: `0 0 ${cols * (size + gap)} ${rows * (size + gap)}`, class: "sheet-svg", "aria-hidden": "true" });
  for (let i = 0; i < n; i++) {
    const o = t.correct.ours[i] === "1", m = t.correct.massmatch[i] === "1";
    const kind = o && m ? "both-right" : o ? "only-ours" : m ? "only-control" : "both-wrong";
    svg.append(el("rect", { x: (i % cols) * (size + gap) + 1, y: Math.floor(i / cols) * (size + gap) + 1, width: size - 1, height: size - 1, rx: 1.5, class: `cell ${kind}` }));
  }
  host.append(svg);
}

function render(data: StudyData): void {
  const trials = data.trials as Trial[];
  $("#finding").textContent = claim(data, "C1");
  $("#control-result").textContent = claim(data, "C3");
  const t0 = counts(trials[0]);
  $("#example").textContent = `Saved example, trial 0: of ${t0.total} test images, ${t0.onlyOurs} were right only under the learned weights and ${t0.onlyControl} only under the control.`;
  $("#chart-desc").textContent = `${claim(data, "C2")} ${claim(data, "C5")}`;
  $("#ext-r").textContent = claim(data, "C4");
  $("#ext-c1").textContent = claim(data, "C1");
  $("#ext-c2").textContent = claim(data, "C2");
  $("#ext-c5").textContent = claim(data, "C5");
  $("#rep-c6").textContent = claim(data, "C6");
  $("#rep-c8").textContent = claim(data, "C8");
  $("#lim-c9").textContent = claim(data, "C9");
  $("#lim-c7").textContent = claim(data, "C7");
  const list = $("#claims-list");
  list.replaceChildren(...data.claims.map((c) => { const li = document.createElement("li"); li.textContent = `${c.id}: ${c.text}`; return li; }));
  $("#provenance").textContent = `Data version ${data.package_version}, data sha256 ${data.data_sha256}.`;

  const prefs = readPrefs<Prefs>(PREFS_KEY, { trial: 0 });
  let current = Number.isInteger(prefs.trial) && trials.some((t) => t.trial === prefs.trial) ? prefs.trial : 0;
  const buttons = $("#trial-buttons");
  buttons.replaceChildren(...trials.map((t) => {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.trial = String(t.trial);
    b.textContent = `Trial ${t.trial}`;
    b.addEventListener("click", () => { playback.pause(); select(t.trial); });
    return b;
  }));

  function select(trial: number): void {
    current = trial;
    const t = trials.find((x) => x.trial === trial)!;
    const c = counts(t);
    buttons.querySelectorAll<HTMLButtonElement>("button").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.trial) === trial)));
    $("#compare").textContent = `Trial ${trial}: test error ${t.error_pct.ours.toFixed(1)}% with learned reweighting, ${t.error_pct.massmatch.toFixed(1)}% with the mass-matched control, ${t.error_pct.baseline.toFixed(1)}% for the plain baseline. Of ${c.total} test images, ${c.onlyOurs} were right only under the learned weights and ${c.onlyControl} only under the control.`;
    drawSheet(t);
    drawChart(trials, trial);
    writePrefs(PREFS_KEY, { trial });
  }

  const playBtn = $<HTMLButtonElement>("#play");
  const pauseBtn = $<HTMLButtonElement>("#pause");
  const playState = $("#playstate");
  const playback = new Playback(trials.length, 900, (i) => select(trials[i].trial), (s) => { playState.textContent = s; });
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.onclick = () => { playback.jump(0); playback.play(); };
  pauseBtn.onclick = () => playback.pause();

  $<HTMLButtonElement>("#export").onclick = () => {
    const t = trials.find((x) => x.trial === current)!;
    const c = counts(t);
    downloadJson(`reweight-trial-${current}.json`, {
      setting: "MNIST 4 vs 9, class 9 at 99.5% of training images",
      trial: current,
      error_pct: t.error_pct,
      only_ours_right: c.onlyOurs,
      only_control_right: c.onlyControl,
      both_wrong: c.bothWrong,
      correct: { ours: t.correct.ours, massmatch: t.correct.massmatch },
    }, data, ["C10", "C11"]);
  };
  select(current);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.trials)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
