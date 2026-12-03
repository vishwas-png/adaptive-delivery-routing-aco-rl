/*
 * Mid-Semester presentation, built to the NSUT guidelines:
 *   - 15 slides in the prescribed order
 *   - ALL text in Times New Roman, minimum 24 pt (titles 36 pt)
 *   - short bullet statements, one main idea per slide, figures/tables/flowchart
 *
 * Run from docs/presentation:   node build_slides.js
 * Numbers come from results/*.csv and docs/RESULTS.md (simulated, preliminary where marked).
 */
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");

const A = (f) => path.join(__dirname, "assets", f);
const eqSize = JSON.parse(fs.readFileSync(A("eq_sizes.json")));
const rl = JSON.parse(fs.readFileSync(A("rl_greedy_seed0.json")));
// Speaker notes: one source of truth shared with SPEAKER_SCRIPT.md and the learning files
const NOTES = JSON.parse(fs.readFileSync(path.join(__dirname, "speaker_notes.json")));
const ROLE = { A: "Member A (environment & baselines)", B: "Member B (ACO)", C: "Member C (Q-learning)", D: "Member D (dynamic re-planning & integration)" };
function notesFor(n) {
  const e = NOTES.find((x) => x.slide === n);
  let t = "Presenter: " + e.presenters.map((p) => ROLE[p]).join(" + ") + "  |  Time: " + e.time + "\n\n" + e.script;
  if (e.handover) t += "\n\nHandover: " + e.handover;
  if (e.questions.length) t += "\n\nLikely questions:\n- " + e.questions.join("\n- ");
  t += "\n\nRevise: " + e.backing;
  return t;
}

// ---------------- team placeholders (edit these) ----------------
const TEAM = [
  "[Student Name 1] ([Roll No.])",
  "[Student Name 2] ([Roll No.])",
  "[Student Name 3] ([Roll No.])",
  "[Student Name 4] ([Roll No.])",
];
const GUIDE = "[Name of Supervisor]";
// -----------------------------------------------------------------

const FONT = "Times New Roman";
const DARK = "0F3D3E";   // deep teal (dominant)
const TINT = "E7F1EF";   // light teal tint for cards
const AMBER = "D98E04";  // accent (route / signal colour)
const INK = "1B2A2F";
const MUTED = "3E5155";
const WHITE = "FFFFFF";
const MIN = 24;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13.333 x 7.5 in
pres.title = "Adaptive Route Planning for Dynamic Delivery Systems";
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };

const W = 13.333, M = 0.6;

function txt(slide, text, o) {
  slide.addText(text, Object.assign({ isTextBox: true, fontFace: FONT, fontSize: MIN, color: INK, margin: 0.05, valign: "top" }, o));
}
function title(slide, t, sub) {
  txt(slide, t, { x: M, y: 0.35, w: W - 2 * M, h: 0.75, fontSize: 36, bold: true, color: DARK, valign: "middle" });
  if (sub) txt(slide, sub, { x: M, y: 1.05, w: W - 2 * M, h: 0.5, fontSize: 24, italic: true, color: MUTED });
}
function slideNo(slide, color) {
  slide.slideNumber = { x: W - 1.0, y: 6.95, w: 0.7, h: 0.45, fontFace: FONT, fontSize: MIN, color: color || MUTED, align: "right" };
}
function bullets(slide, items, o, labelColor) {
  const runs = [];
  items.forEach((it, i) => {
    const last = i === items.length - 1;
    if (Array.isArray(it)) {                         // [boldLabel, rest]
      runs.push({ text: it[0], options: { bold: true, bullet: { indent: 22 }, color: labelColor || DARK } });
      runs.push({ text: it[1], options: { breakLine: !last } });
    } else {
      runs.push({ text: it, options: { bullet: { indent: 22 }, breakLine: !last } });
    }
  });
  txt(slide, runs, Object.assign({ paraSpaceAfter: 10 }, o));
}
function circle(slide, label, x, y, d, fill, color) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill || DARK }, line: { color: fill || DARK } });
  txt(slide, label, { x, y, w: d, h: d, align: "center", valign: "middle", bold: true, color: color || WHITE, margin: 0 });
}
function card(slide, x, y, w, h, fill) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill || TINT }, line: { color: fill || TINT } });
}
function eq(slide, name, x, y, maxW) {
  let [w, h] = eqSize[name];
  if (maxW) { h = h * maxW / w; w = maxW; }   // scale to the given width
  slide.addImage({ path: A(name + ".png"), x, y, w, h });
  return h;
}
function table(slide, rows, o, widths) {
  const data = rows.map((r, i) => r.map((c) => ({
    text: c,
    options: i === 0
      ? { bold: true, color: WHITE, fill: { color: DARK }, fontFace: FONT, fontSize: MIN }
      : { color: INK, fill: { color: i % 2 ? WHITE : TINT }, fontFace: FONT, fontSize: MIN },
  })));
  slide.addTable(data, Object.assign({ colW: widths, border: { type: "solid", pt: 0.75, color: "C9D6D3" }, valign: "middle", margin: [0.04, 0.08, 0.04, 0.08] }, o));
}

// ================= 1. TITLE =================
{
  const s = pres.addSlide(); s.background = { color: DARK };
  txt(s, "B.Tech Project-II  |  Mid-Semester Evaluation", { x: M, y: 0.45, w: 9, h: 0.5, color: "BFD8D3" });
  txt(s, "Adaptive Route Planning for Dynamic Delivery Systems Using Ant Colony Optimization and Reinforcement Learning",
    { x: M, y: 1.0, w: 9.2, h: 2.25, fontSize: 36, bold: true, color: WHITE, valign: "middle" });
  txt(s, "Submitted by", { x: M, y: 3.55, w: 5, h: 0.45, bold: true, color: "F2C46D" });
  txt(s, TEAM.map((t, i) => ({ text: t, options: { breakLine: i < TEAM.length - 1 } })), { x: M, y: 4.0, w: 6.2, h: 1.9, color: WHITE });
  txt(s, "Under the guidance of", { x: 7.1, y: 3.55, w: 5.6, h: 0.45, bold: true, color: "F2C46D" });
  txt(s, GUIDE, { x: 7.1, y: 4.0, w: 5.6, h: 0.5, color: WHITE });
  txt(s, "Department of Electronics & Communication Engineering\nNetaji Subhas University of Technology, New Delhi  |  September 2026",
    { x: M, y: 6.1, w: W - 2 * M, h: 0.95, color: "BFD8D3" });
  s.addShape(pres.shapes.OVAL, { x: 10.3, y: 0.75, w: 2.45, h: 2.45, fill: { color: WHITE }, line: { color: WHITE } });
  s.addImage({ path: A("nsut_logo.png"), x: 10.45, y: 0.9, w: 2.15, h: 2.15 });
  s.addNotes(notesFor(1));
}

// ================= 2. INTRODUCTION =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Introduction");
  const rows = [
    ["Background", "One delivery van, many stops per round"],
    ["Motivation", "Traffic and new orders change mid-route"],
    ["Problem", "Best visiting order + re-plan on the go"],
    ["Relevance", "Less time and fuel for delivery fleets"],
  ];
  rows.forEach((r, i) => {
    const y = 1.45 + i * 1.28;
    circle(s, String(i + 1), M, y + 0.08, 0.7);
    txt(s, r[0], { x: M + 0.9, y, w: 6.2, h: 0.45, bold: true, color: DARK });
    txt(s, r[1], { x: M + 0.9, y: y + 0.45, w: 6.4, h: 0.5, color: INK });
  });
  card(s, 8.1, 1.45, 4.63, 2.2);
  txt(s, "Google Maps (Dijkstra)", { x: 8.3, y: 1.6, w: 4.3, h: 0.5, bold: true, color: DARK });
  txt(s, "Fastest path from A to B: one trip", { x: 8.3, y: 2.15, w: 4.3, h: 1.3 });
  card(s, 8.1, 3.9, 4.63, 2.75, "FBEFD9");
  txt(s, "Our delivery problem", { x: 8.3, y: 4.05, w: 4.3, h: 0.5, bold: true, color: "8A5A00" });
  txt(s, "Order of 15 stops: 15! ≈ 1.3 trillion possible routes", { x: 8.3, y: 4.6, w: 4.3, h: 1.9 });
  s.addNotes(notesFor(2));
}

// ================= 3. OBJECTIVES =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Objectives");
  const objs = [
    "Build a seeded road-network simulator",
    "Implement baselines: Nearest-Neighbour, 2-opt",
    "Implement Ant Colony Optimization (ACO)",
    "Implement a Q-learning (RL) prototype",
    "Re-plan after traffic spikes and new orders",
  ];
  objs.forEach((o, i) => {
    const y = 1.35 + i * 0.95;
    circle(s, String(i + 1), M, y, 0.65, i < 4 ? DARK : AMBER);
    txt(s, o, { x: M + 0.85, y: y + 0.05, w: 7.2, h: 0.6, valign: "middle" });
  });
  card(s, 8.9, 1.35, 3.83, 4.45);
  txt(s, "Expected deliverables", { x: 9.1, y: 1.5, w: 3.5, h: 0.5, bold: true, color: DARK });
  bullets(s, ["Tested, modular code", "Comparison over 10 cities", "Figures and live demo", "Mid-sem report"], { x: 9.1, y: 2.1, w: 3.5, h: 3.5 });
  s.addNotes(notesFor(3));
}

// ================= 4. TECHNICAL BACKGROUND I =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Technical Background I: Problem Model");
  bullets(s, [
    ["Road network: ", "graph of intersections and roads"],
    ["Travel time per road:", ""],
  ], { x: M, y: 1.35, w: 7.4, h: 1.2 });
  eq(s, "eq_travel", M + 0.6, 2.45);
  bullets(s, [
    ["Dijkstra: ", "fastest time between every pair of stops"],
    ["Goal: ", "minimum total route time"],
  ], { x: M, y: 3.35, w: 7.4, h: 1.2 });
  eq(s, "eq_route", M + 0.6, 4.45, 5.8);
  bullets(s, [["Baselines: ", "Nearest-Neighbour, 2-opt; exact Held–Karp for reference"]], { x: M, y: 5.85, w: 7.6, h: 1.0 });
  s.addImage({ path: A("01_city.png"), x: 8.6, y: 1.3, w: 4.2, h: 4.2 * 867 / 831 });
  s.addNotes(notesFor(4));
}

// ================= 5. TECHNICAL BACKGROUND II =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Technical Background II: ACO and Q-learning");
  card(s, M, 1.3, W - 2 * M, 2.75);
  txt(s, "Ant Colony Optimization", { x: M + 0.25, y: 1.4, w: 6, h: 0.5, bold: true, color: DARK });
  bullets(s, ["τ: pheromone, memory of good legs", "η: closeness, 1 / travel time", "ρ: evaporation, forgets old choices"], { x: M + 0.25, y: 1.95, w: 5.6, h: 2.0 });
  eq(s, "eq_aco_p", 6.9, 1.38, 5.6);
  eq(s, "eq_aco_u", 6.9, 3.12, 4.6);
  card(s, M, 4.2, W - 2 * M, 2.05);
  txt(s, "Q-learning (Reinforcement Learning)", { x: M + 0.25, y: 4.3, w: 7, h: 0.5, bold: true, color: DARK });
  txt(s, "State: position + stops done  |  Action: next stop  |  Reward: − travel time", { x: M + 0.25, y: 4.8, w: 11.6, h: 0.5 });
  eq(s, "eq_q", M + 0.6, 5.35, 9.0);
  txt(s, "Tools: Python 3.12, NumPy, NetworkX, Pandas, Matplotlib", { x: M, y: 6.4, w: 10.8, h: 0.5, italic: true, color: MUTED });
  s.addNotes(notesFor(5));
}

// ================= 6. LITERATURE SURVEY I =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Literature Survey I: Routing and ACO");
  table(s, [
    ["Work", "Key idea / finding", "Gap / our use"],
    ["Dantzig & Ramser [1], 1959", "Defined the vehicle routing problem", "Static; defines our problem"],
    ["Croes [10], 1958", "2-opt removes route crossings", "Local optimum; our baseline"],
    ["Dorigo et al. [6], [7], 1996–97", "Ant System / ACS for TSP", "Static; basis of our ACO"],
    ["Guntsch & Middendorf [13], 2001", "Partial pheromone reset for dynamic TSP", "Basis of our warm start"],
  ], { x: M, y: 1.35, w: W - 2 * M, rowH: 0.95 }, [3.9, 4.4, 3.83]);
  s.addNotes(notesFor(6));
}

// ================= 7. LITERATURE SURVEY II =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Literature Survey II: Dynamic Routing and RL");
  table(s, [
    ["Work", "Key idea / finding", "Gap / our use"],
    ["Pillac et al. [4], 2013", "Review of dynamic VRP", "Frames our two events"],
    ["Watkins & Dayan [15], 1992", "Q-learning", "Table: small problems only"],
    ["Gambardella & Dorigo [20], 1995", "Ant-Q: ACO + Q-learning", "Idea for our end-sem hybrid"],
    ["Nazari [18], Kool [19], 2018–19", "Deep RL for VRP / TSP", "Heavy training, GPU"],
  ], { x: M, y: 1.35, w: W - 2 * M, rowH: 0.8 }, [4.1, 4.2, 3.83]);
  card(s, M, 5.75, W - 2 * M, 1.1, "FBEFD9");
  txt(s, "Gap: no simple, reproducible side-by-side of heuristics, ACO and RL under the same dynamic events",
    { x: M + 0.2, y: 5.8, w: W - 2 * M - 0.4, h: 1.0, valign: "middle", color: "5A3B00" });
  s.addNotes(notesFor(7));
}

// ================= 8. METHODOLOGY =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Proposed Methodology / Work Flow");
  const bw = 2.75, bh = 1.75, gap = 0.4, x0 = M + 0.15;
  const top = [
    ["Input", "city, traffic, stops"],
    ["Dijkstra", "travel-time matrix"],
    ["Planners", "NN, 2-opt, ACO, Q-learning"],
    ["Execute", "van drives the plan"],
  ];
  const bottom = [
    ["Output", "routes, metrics, figures"],
    ["Re-plan", "from current stop"],
    ["Events", "traffic jam + new order"],
  ];
  top.forEach((b, i) => {
    const x = x0 + i * (bw + gap);
    card(s, x, 1.45, bw, bh, i === 0 ? "E4E8E9" : TINT);
    txt(s, [{ text: b[0], options: { bold: true, color: DARK, breakLine: true } }, { text: b[1] }], { x: x + 0.1, y: 1.55, w: bw - 0.2, h: bh - 0.2, align: "center", valign: "middle" });
    if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + bw + 0.05, y: 1.45 + bh / 2 - 0.15, w: gap - 0.1, h: 0.3, fill: { color: AMBER }, line: { color: AMBER } });
  });
  // down arrow from Execute to Events
  const xE = x0 + 3 * (bw + gap);
  s.addShape(pres.shapes.DOWN_ARROW, { x: xE + bw / 2 - 0.2, y: 1.45 + bh + 0.08, w: 0.4, h: 0.55, fill: { color: AMBER }, line: { color: AMBER } });
  bottom.forEach((b, i) => {
    const x = x0 + (i + 1) * (bw + gap);
    card(s, x, 3.9, bw, bh, i === 2 ? "FBEFD9" : i === 0 ? "E4E8E9" : TINT);
    txt(s, [{ text: b[0], options: { bold: true, color: DARK, breakLine: true } }, { text: b[1] }], { x: x + 0.1, y: 4.0, w: bw - 0.2, h: bh - 0.2, align: "center", valign: "middle" });
    if (i < 2) s.addShape(pres.shapes.LEFT_ARROW, { x: x + bw + 0.05, y: 3.9 + bh / 2 - 0.15, w: gap - 0.1, h: 0.3, fill: { color: AMBER }, line: { color: AMBER } });
  });
  txt(s, "Evaluated on 10 seeded cities: mean ± std and city-by-city wins", { x: M, y: 6.05, w: W - 2 * M, h: 0.55, italic: true, color: MUTED });
  s.addNotes(notesFor(8));
}

// ================= 9. WORK COMPLETED I =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Work Completed I: Simulator, Baselines and ACO");
  s.addChart(pres.charts.BAR, [{ name: "% above optimum", labels: ["Q-learning", "ACO + 2-opt", "ACO", "NN + 2-opt", "NN"], values: [0.0, 0.0, 0.07, 1.65, 9.43] }], {
    x: M, y: 1.3, w: 7.7, h: 5.4, barDir: "bar", chartColors: [DARK], barGapWidthPct: 60,
    showTitle: true, title: "% above optimum (8 stops, 10 cities)", titleFontFace: FONT, titleFontSize: MIN, titleColor: INK,
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0.00"%"', dataLabelFontFace: FONT, dataLabelFontSize: MIN, dataLabelColor: INK,
    catAxisLabelFontFace: FONT, catAxisLabelFontSize: MIN, catAxisLabelColor: INK, catAxisLabelRotate: 0,
    valAxisLabelFontFace: FONT, valAxisLabelFontSize: MIN, valAxisLabelColor: MUTED, valAxisMinVal: 0, valAxisMaxVal: 12, valAxisMajorUnit: 4,
    valGridLine: { color: "E3E8E7", size: 0.75 }, catGridLine: { style: "none" }, showLegend: false,
  });
  card(s, 8.5, 1.3, 4.23, 2.35);
  txt(s, "12.6%", { x: 8.7, y: 1.4, w: 3.9, h: 1.0, fontSize: 60, bold: true, color: DARK });
  txt(s, "faster than NN at 20 stops (109.7 → 95.9 min)", { x: 8.7, y: 2.4, w: 3.9, h: 1.2 });
  bullets(s, ["Seeded city + Dijkstra matrix", "NN, 2-opt, exact reference", "ACO: 20 ants × 100 iterations", "8 automated tests pass"], { x: 8.5, y: 3.9, w: 4.3, h: 2.8 });
  s.addNotes(notesFor(9));
}

// ================= 10. WORK COMPLETED II =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Work Completed II: Q-learning (Preliminary)");
  const labels = rl.episodes.map((e) => (e % 5000 === 0 || e === 19999) ? (Math.round(e / 1000) + "k") : "");
  s.addChart(pres.charts.LINE, [
    { name: "Greedy route from Q-table", labels, values: rl.greedy_cost },
    { name: "True optimum", labels, values: rl.episodes.map(() => rl.optimum) },
  ], {
    x: M, y: 1.3, w: 7.6, h: 5.4, chartColors: [DARK, AMBER], lineSize: 3, lineDataSymbol: "none",
    dataLabelFontFace: FONT, dataLabelFontSize: MIN,
    showTitle: true, title: "Route time (min) vs training episodes", titleFontFace: FONT, titleFontSize: MIN, titleColor: INK,
    catAxisLabelFontFace: FONT, catAxisLabelFontSize: MIN, catAxisLabelColor: INK, catAxisLabelFrequency: 1, catAxisLabelRotate: 0,
    valAxisLabelFontFace: FONT, valAxisLabelFontSize: MIN, valAxisLabelColor: MUTED, valAxisMinVal: 60, valAxisMaxVal: 140, valAxisMajorUnit: 20,
    valGridLine: { color: "E3E8E7", size: 0.75 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontFace: FONT, legendFontSize: MIN,
  });
  const stats = [["≈ 6,000", "episodes to reach the optimum (8 stops)"], ["≈ 40,000", "episodes needed at 10 stops"], ["22 million", "states at 20 stops: table can't scale"]];
  stats.forEach((st, i) => {
    const y = 1.3 + i * 1.8;
    card(s, 8.5, y, 4.23, 1.6);
    txt(s, st[0], { x: 8.7, y: y + 0.05, w: 3.9, h: 0.7, fontSize: 40, bold: true, color: DARK });
    txt(s, st[1], { x: 8.7, y: y + 0.75, w: 3.9, h: 0.8 });
  });
  s.addNotes(notesFor(10));
}

// ================= 11. WORK COMPLETED III =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Work Completed III: Re-planning (Preliminary)");
  s.addImage({ path: A("11_dynamic_before_after_seed0.png"), x: M, y: 1.4, w: 7.7, h: 7.7 * 868 / 1542 });
  txt(s, "Left: morning plan. Right: jam + new order, adapted route.", { x: M, y: 5.85, w: 7.7, h: 0.9, color: MUTED, italic: true });
  const stats = [["100.3 → 97.2", "minutes on this city (= optimum)"], ["4.0–5.6 min", "average saving, 15 stops, 10 cities"], ["1 / 10", "cities where warm ACO did worse than no re-plan"]];
  stats.forEach((st, i) => {
    const y = 1.4 + i * 1.8;
    card(s, 8.6, y, 4.13, 1.6);
    txt(s, st[0], { x: 8.8, y: y + 0.05, w: 3.8, h: 0.7, fontSize: 36, bold: true, color: DARK });
    txt(s, st[1], { x: 8.8, y: y + 0.75, w: 3.8, h: 0.8 });
  });
  s.addNotes(notesFor(11));
}

// ================= 12. PROGRESS vs PLAN =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Progress Against Original Plan");
  table(s, [
    ["Stage", "Activity", "Status"],
    ["1", "Problem formulation, setup", "Completed"],
    ["2", "Simulation environment", "Completed"],
    ["3", "Baselines (NN, 2-opt)", "Completed"],
    ["4", "Ant Colony Optimization", "Completed"],
    ["5", "Dynamic re-planning + RL", "Completed"],
    ["6", "Hybrid ACO + RL", "Pending"],
    ["7", "Scale-up, more experiments", "Pending"],
    ["8", "Final system and report", "Pending"],
  ], { x: M, y: 1.3, w: 7.6, rowH: 0.6 }, [1.1, 4.6, 1.9]);
  card(s, 8.6, 1.3, 4.13, 5.4, "FBEFD9");
  txt(s, "Deviations", { x: 8.8, y: 1.45, w: 3.8, h: 0.5, bold: true, color: "8A5A00" });
  bullets(s, ["Synthetic city: repeatable events", "Tabular RL: enough at 10 stops", "Hybrid moved to end-sem"], { x: 8.8, y: 2.05, w: 3.8, h: 4.5 });
  s.addNotes(notesFor(12));
}

// ================= 13. WORK TO BE COMPLETED =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Work to be Completed by End Semester");
  const steps = [
    ["Oct, weeks 1–2", "Stage 6", "Hybrid ACO + RL planner"],
    ["Oct wk 3 – Nov wk 1", "Stage 7", "Scale up (DQN), more cities, statistical tests"],
    ["Nov, weeks 2–3", "Stage 8", "Final system, demo and report"],
  ];
  steps.forEach((st, i) => {
    const x = M + i * 4.1;
    card(s, x, 1.45, 3.8, 3.6);
    circle(s, String(6 + i), x + 0.25, 1.65, 0.75, AMBER);
    txt(s, st[1], { x: x + 1.15, y: 1.75, w: 2.5, h: 0.55, bold: true, color: DARK });
    txt(s, st[0], { x: x + 0.25, y: 2.55, w: 3.4, h: 0.55, italic: true, color: MUTED });
    txt(s, st[2], { x: x + 0.25, y: 3.15, w: 3.4, h: 1.8 });
  });
  card(s, M, 5.35, W - 2 * M, 1.3, "E4E8E9");
  txt(s, "Expected result: hybrid planner compared with baselines and ACO, statistically tested", { x: M + 0.2, y: 5.4, w: W - 2 * M - 0.4, h: 1.2, valign: "middle" });
  s.addNotes(notesFor(13));
}

// ================= 14. CONCLUSION =================
{
  const s = pres.addSlide(); slideNo(s, "BFD8D3"); s.background = { color: DARK };
  txt(s, "Conclusion / Current Status", { x: M, y: 0.35, w: W - 2 * M, h: 0.75, fontSize: 36, bold: true, color: WHITE, valign: "middle" });
  const stats = [["0.07%", "ACO gap to optimum (8 stops)"], ["10 / 10", "Q-learning optimal (8 stops)"], ["4.0–5.6", "minutes saved by re-planning"]];
  stats.forEach((st, i) => {
    const x = M + i * 4.1;
    txt(s, st[0], { x, y: 1.35, w: 3.8, h: 1.0, fontSize: 54, bold: true, color: "F2C46D" });
    txt(s, st[1], { x, y: 2.35, w: 3.8, h: 0.9, color: WHITE });
  });
  bullets(s, [
    ["Status: ", "Stages 1–5 of 8 complete"],
    ["Challenges solved: ", "RL tuning, jam design, warm-start stagnation"],
    ["Expected outcome: ", "tested hybrid ACO + RL planner"],
  ], { x: M, y: 3.7, w: W - 2 * M, h: 2.6, color: WHITE }, "F2C46D");
  s.addNotes(notesFor(14));
}

// ================= 15. REFERENCES =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "References");
  const refs = [
    "[1] G. B. Dantzig and J. H. Ramser, “The truck dispatching problem,” Manage. Sci., vol. 6, no. 1, pp. 80–91, 1959.",
    "[2] E. W. Dijkstra, “A note on two problems in connexion with graphs,” Numer. Math., vol. 1, pp. 269–271, 1959.",
    "[6] M. Dorigo, V. Maniezzo, and A. Colorni, “Ant system,” IEEE Trans. SMC-B, vol. 26, no. 1, pp. 29–41, 1996.",
    "[8] R. S. Sutton and A. G. Barto, Reinforcement Learning: An Introduction, 2nd ed. MIT Press, 2018.",
    "[13] M. Guntsch and M. Middendorf, “Pheromone modification strategies for ant algorithms applied to dynamic TSP,” in EvoWorkshops, LNCS 2037, 2001.",
    "[15] C. J. C. H. Watkins and P. Dayan, “Q-learning,” Mach. Learn., vol. 8, pp. 279–292, 1992.",
  ];
  txt(s, refs.map((r, i) => ({ text: r, options: { breakLine: i < refs.length - 1 } })), { x: M, y: 1.2, w: W - 2 * M, h: 5.5, paraSpaceAfter: 4 });
  txt(s, "Full list of 25 IEEE references in the mid-sem report", { x: M, y: 6.85, w: 10.5, h: 0.5, italic: true, color: MUTED });
  s.addNotes(notesFor(15));
}

// PowerPoint (esp. Mac) shows pptxgenjs's multi-level category references as index numbers
// (1.0, 2.0, ...). Rewrite them as plain single-level text categories before saving.
const JSZip = require("jszip");
function singleLevelCategories(xml) {
  return xml.replace(/<c:multiLvlStrRef>\s*(<c:f>[\s\S]*?<\/c:f>)\s*<c:multiLvlStrCache>\s*(<c:ptCount val="\d+"\/>)\s*<c:lvl>([\s\S]*?)<\/c:lvl>\s*<\/c:multiLvlStrCache>\s*<\/c:multiLvlStrRef>/g,
    "<c:strRef>$1<c:strCache>$2$3</c:strCache></c:strRef>");
}
pres.write({ outputType: "nodebuffer" }).then(async (buf) => {
  const zip = await JSZip.loadAsync(buf);
  for (const name of Object.keys(zip.files).filter((n) => /^ppt\/charts\/chart\d+\.xml$/.test(n))) {
    zip.file(name, singleLevelCategories(await zip.file(name).async("string")));
  }
  const out = path.join(__dirname, "Mid_Sem_Presentation.pptx");
  fs.writeFileSync(out, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  console.log("wrote", out);
});
