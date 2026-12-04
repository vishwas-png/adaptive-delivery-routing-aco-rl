/*
 * End-Semester presentation, same NSUT rules as the mid-sem deck:
 *   - 15 slides, ALL text Times New Roman, minimum 24 pt (titles 36 pt)
 *   - one main idea per slide, figures/tables/flowchart
 *
 * Run from docs/presentation:   node build_endsem_slides.js
 * Writes End_Sem_Presentation.pptx and END_SEM_SPEAKER_SCRIPT.md (both from endsem_speaker_notes.json).
 * Every number comes from results/*.csv (50 cities for static/one-event, 30 days for the uncertain day).
 */
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");

const A = (f) => path.join(__dirname, "assets", f);
const FIG = (f) => path.join(__dirname, "..", "report", "figures", f);
const NOTES = JSON.parse(fs.readFileSync(path.join(__dirname, "endsem_speaker_notes.json")));
const ROLE = { A: "Member A (city & simple methods)", B: "Member B (ACO)", C: "Member C (RL)", D: "Member D (uncertain day, experiments & statistics)" };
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
const DARK = "0F3D3E", TINT = "E7F1EF", AMBER = "D98E04", SAND = "FBEFD9", GREY = "E4E8E9";
const INK = "1B2A2F", MUTED = "3E5155", WHITE = "FFFFFF", GOLD = "F2C46D", PALE = "BFD8D3";
const MIN = 24;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13.333 x 7.5 in
pres.title = "Adaptive Route Planning for Dynamic Delivery Systems - End Semester";
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };
const W = 13.333, M = 0.6;

const LAYOUT = [];   // every text box, for the fit check:  CHECK=layout.json node build_endsem_slides.js
function txt(slide, text, o) {
  const opts = Object.assign({ isTextBox: true, fontFace: FONT, fontSize: MIN, color: INK, margin: 0.05, valign: "top" }, o);
  const runs = typeof text === "string" ? [{ text, options: {} }] : text;
  LAYOUT.push({ slide: pres.slides.length, x: opts.x, y: opts.y, w: opts.w, h: opts.h, size: opts.fontSize,
    runs: runs.map((r) => (r.options = r.options || {}, { text: r.text, bold: !!(r.options.bold || opts.bold), br: !!r.options.breakLine, bullet: !!r.options.bullet })),
    space: opts.paraSpaceAfter || 0 });
  slide.addText(text, opts);
}
function title(slide, t) {
  txt(slide, t, { x: M, y: 0.35, w: W - 2 * M, h: 0.75, fontSize: 36, bold: true, color: DARK, valign: "middle" });
}
function slideNo(slide, color) {
  slide.slideNumber = { x: W - 1.0, y: 6.95, w: 0.7, h: 0.45, fontFace: FONT, fontSize: MIN, color: color || MUTED, align: "right" };
}
function bullets(slide, items, o, labelColor) {
  const runs = [];
  items.forEach((it, i) => {
    const last = i === items.length - 1;
    if (Array.isArray(it)) {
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
function stat(slide, x, y, w, h, big, small, fill, bigSize) {
  card(slide, x, y, w, h, fill);
  txt(slide, big, { x: x + 0.2, y: y + 0.08, w: w - 0.4, h: 0.7, fontSize: bigSize || 36, bold: true, color: fill === SAND ? "8A5A00" : DARK });
  txt(slide, small, { x: x + 0.2, y: y + 0.8, w: w - 0.4, h: h - 0.9 });
}
function table(slide, rows, o, widths, boldRow) {
  const data = rows.map((r, i) => r.map((c) => ({
    text: c,
    options: i === 0
      ? { bold: true, color: WHITE, fill: { color: DARK }, fontFace: FONT, fontSize: MIN }
      : { color: INK, bold: i === boldRow, fill: { color: i === boldRow ? SAND : (i % 2 ? WHITE : TINT) }, fontFace: FONT, fontSize: MIN },
  })));
  slide.addTable(data, Object.assign({ colW: widths, border: { type: "solid", pt: 0.75, color: "C9D6D3" }, valign: "middle", margin: [0.04, 0.08, 0.04, 0.08] }, o));
}
function flowBox(slide, x, y, w, h, head, body, fill) {
  card(slide, x, y, w, h, fill);
  txt(slide, [{ text: head, options: { bold: true, color: DARK, breakLine: true } }, { text: body }],
    { x: x + 0.08, y: y + 0.05, w: w - 0.16, h: h - 0.1, align: "center", valign: "middle" });
}
const arrow = (slide, kind, x, y, w, h) => slide.addShape(pres.shapes[kind], { x, y, w, h, fill: { color: AMBER }, line: { color: AMBER } });
const CHART_TEXT = {
  titleFontFace: FONT, titleFontSize: MIN, titleColor: INK,
  dataLabelFontFace: FONT, dataLabelFontSize: MIN, dataLabelColor: INK,
  catAxisLabelFontFace: FONT, catAxisLabelFontSize: MIN, catAxisLabelColor: INK, catAxisLabelRotate: 0,
  valAxisLabelFontFace: FONT, valAxisLabelFontSize: MIN, valAxisLabelColor: MUTED,
  valGridLine: { color: "E3E8E7", size: 0.75 }, catGridLine: { style: "none" }, showLegend: false,
};

// ================= 1. TITLE =================
{
  const s = pres.addSlide(); s.background = { color: DARK };
  txt(s, "B.Tech Project-II  |  End-Semester Evaluation", { x: M, y: 0.45, w: 9, h: 0.5, color: PALE });
  txt(s, "Adaptive Route Planning for Dynamic Delivery Systems Using Ant Colony Optimization and Reinforcement Learning",
    { x: M, y: 0.95, w: 9.2, h: 2.5, fontSize: 36, bold: true, color: WHITE, valign: "middle" });
  txt(s, "Submitted by", { x: M, y: 3.55, w: 5, h: 0.45, bold: true, color: GOLD });
  txt(s, TEAM.map((t, i) => ({ text: t, options: { breakLine: i < TEAM.length - 1 } })), { x: M, y: 4.0, w: 6.2, h: 1.9, color: WHITE });
  txt(s, "Under the guidance of", { x: 7.1, y: 3.55, w: 5.6, h: 0.45, bold: true, color: GOLD });
  txt(s, GUIDE, { x: 7.1, y: 4.0, w: 5.6, h: 0.5, color: WHITE });
  txt(s, "Department of Electronics & Communication Engineering\nNetaji Subhas University of Technology, New Delhi  |  December 2026",
    { x: M, y: 6.1, w: W - 2 * M, h: 0.95, color: PALE });
  s.addShape(pres.shapes.OVAL, { x: 10.3, y: 0.75, w: 2.45, h: 2.45, fill: { color: WHITE }, line: { color: WHITE } });
  s.addImage({ path: A("nsut_logo.png"), x: 10.45, y: 0.9, w: 2.15, h: 2.15 });
  s.addNotes(notesFor(1));
}

// ================= 2. INTRODUCTION / PROBLEM =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Introduction: The Delivery Problem");
  // a street with the shop at 0 and houses at +1, -2, +4, -5 minutes
  const x0 = M + 0.4, x1 = W - M - 0.4, toX = (p) => x0 + (p + 5) / 9 * (x1 - x0), yS = 2.25;
  s.addShape(pres.shapes.LINE, { x: x0, y: yS, w: x1 - x0, h: 0, line: { color: MUTED, width: 3 } });
  [["Shop", 0, AMBER], ["A", 1, DARK], ["B", -2, DARK], ["C", 4, DARK], ["D", -5, DARK]].forEach(([n, p, c]) => {
    circle(s, n === "Shop" ? "S" : n, toX(p) - 0.3, yS - 0.3, 0.6, c);
    txt(s, (p > 0 ? "+" : "") + p + " min", { x: toX(p) - 0.8, y: yS + 0.38, w: 1.6, h: 0.45, align: "center", color: MUTED });
  });
  txt(s, "4 houses on one street (S = shop)", { x: M, y: 1.2, w: 8, h: 0.5, italic: true, color: MUTED });
  stat(s, M, 3.35, 3.85, 1.75, "24 min", "S → A → B → C → D → S (zig-zag)", SAND);
  stat(s, M + 4.1, 3.35, 3.85, 1.75, "18 min", "S → A → C → B → D → S (best)");
  stat(s, M + 8.2, 3.35, 3.93, 1.75, "1.3 trillion", "possible orders for 15 houses", GREY);
  bullets(s, [
    ["Problem 1: ", "find a good visiting order, fast"],
    ["Problem 2: ", "jams and new orders appear mid-route: re-plan or not?"],
  ], { x: M, y: 5.35, w: W - 2 * M, h: 1.4 });
  s.addNotes(notesFor(2));
}

// ================= 3. OBJECTIVES =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Objectives");
  const objs = [
    "Simulated city with controllable traffic",
    "Simple methods + exact best answer (small cases)",
    "Ant Colony Optimization (ACO) planner",
    "Q-learning (RL) agent",
    "Re-planning after jams and new orders",
    "End-sem: combine RL with ACO; prove with statistics",
  ];
  objs.forEach((o, i) => {
    const y = 1.3 + i * 0.88;
    circle(s, String(i + 1), M, y, 0.62, i < 5 ? DARK : AMBER);
    txt(s, o, { x: M + 0.85, y: y + 0.02, w: 7.6, h: 0.6, valign: "middle" });
  });
  card(s, 9.0, 1.3, 3.73, 5.15);
  txt(s, "Delivered", { x: 9.2, y: 1.45, w: 3.4, h: 0.5, bold: true, color: DARK });
  bullets(s, ["Tested Python code", "50-city comparisons", "Statistical tests", "Live demo", "Report + slides"], { x: 9.2, y: 2.05, w: 3.4, h: 4.3 });
  s.addNotes(notesFor(3));
}

// ================= 4. LITERATURE SURVEY =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Literature Survey");
  table(s, [
    ["Work", "Idea", "Our use"],
    ["Dantzig & Ramser [1], 1959", "Vehicle routing problem", "Problem definition"],
    ["Dorigo et al. [6], 1996", "Ant System (pheromone)", "Our ACO"],
    ["Guntsch & Middendorf [13], 2001", "Reuse pheromone after a change", "Warm start"],
    ["Watkins & Dayan [15], 1992", "Q-learning", "RL agent"],
    ["Kool et al. [19], 2019", "Deep RL for routing", "Needs GPU; future"],
    ["Bertsekas et al. [21], 1997", "Rollout: try both ways", "Replay learning"],
    ["Demšar [23]; Holm [25]", "Fair algorithm comparison", "Statistical tests"],
  ], { x: M, y: 1.25, w: W - 2 * M, rowH: 0.66 }, [4.6, 4.3, 3.23]);
  s.addNotes(notesFor(4));
}

// ================= 5. PROJECT JOURNEY =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Project Journey: What Led to What");
  const row1 = [["1–3", "City + simple methods"], ["4", "ACO: best routes"], ["5", "Re-plan after a jam"], ["At mid-sem", "Plan: RL picks method"]];
  const row2 = [["6", "Uncertain day; RL decides WHEN"], ["7", "50 cities + statistical tests"], ["8", "Final system, report, demo"]];
  const bw = 2.75, gap = 0.37, h = 1.55;
  row1.forEach((b, i) => {
    const x = M + i * (bw + gap);
    flowBox(s, x, 1.3, bw, h, (i === 3 ? "" : "Stage ") + b[0], b[1], i === 3 ? GREY : TINT);
    if (i < 3) arrow(s, "RIGHT_ARROW", x + bw + 0.04, 1.3 + h / 2 - 0.15, gap - 0.08, 0.3);
  });
  card(s, M, 3.1, W - 2 * M, 1.3, SAND);
  txt(s, [{ text: "Check first: ", options: { bold: true, color: "8A5A00" } },
          { text: "a perfect judge gains nothing over \"try all, keep the best\" → ask RL a harder question" }],
    { x: M + 0.2, y: 3.15, w: W - 2 * M - 0.4, h: 1.2, valign: "middle" });
  row2.forEach((b, i) => {
    const x = M + i * (bw + gap + 1.05);
    flowBox(s, x, 4.65, bw + 1.05, h, "Stage " + b[0], b[1]);
    if (i < 2) arrow(s, "RIGHT_ARROW", x + bw + 1.05 + 0.04, 4.65 + h / 2 - 0.15, gap - 0.08, 0.3);
  });
  s.addNotes(notesFor(5));
}

// ================= 6. METHODOLOGY =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Methodology: The Final System");
  const bw = 2.75, bh = 1.65, gap = 0.37, x0 = M;
  const top = [["City", "roads + traffic"], ["Dijkstra", "travel-time table"], ["ACO", "morning plan"], ["Van drives", "checks at each stop"]];
  top.forEach((b, i) => {
    const x = x0 + i * (bw + gap);
    flowBox(s, x, 1.3, bw, bh, b[0], b[1], i === 0 ? GREY : TINT);
    if (i < 3) arrow(s, "RIGHT_ARROW", x + bw + 0.04, 1.3 + bh / 2 - 0.15, gap - 0.08, 0.3);
  });
  const xE = x0 + 3 * (bw + gap);
  arrow(s, "DOWN_ARROW", xE + bw / 2 - 0.2, 1.3 + bh + 0.06, 0.4, 0.5);
  flowBox(s, xE, 3.55, bw, bh, "Changed?", "jam / clear / new order", SAND);
  arrow(s, "LEFT_ARROW", xE - gap + 0.04, 3.55 + bh / 2 - 0.15, gap - 0.08, 0.3);
  const rlX = x0 + (bw + gap), rlW = 2 * bw + gap;
  card(s, rlX, 3.55, rlW, bh, DARK);
  txt(s, [{ text: "RL decision layer", options: { bold: true, color: GOLD, breakLine: true } },
          { text: "27 situations → keep or re-plan", options: { color: WHITE } }],
    { x: rlX + 0.1, y: 3.6, w: rlW - 0.2, h: bh - 0.1, align: "center", valign: "middle" });
  arrow(s, "LEFT_ARROW", rlX - gap + 0.04, 3.55 + bh / 2 - 0.15, gap - 0.08, 0.3);
  flowBox(s, x0, 3.55, bw, bh, "Re-plan", "try all, keep fastest");
  txt(s, "Situation = stops left × promise of a quick re-plan × jam age (3 × 3 × 3)",
    { x: M, y: 5.55, w: W - 2 * M, h: 0.5, italic: true, color: MUTED });
  txt(s, "ACO plans the route; RL decides when ACO should run", { x: M, y: 6.1, w: W - 2 * M, h: 0.5, bold: true, color: DARK });
  s.addNotes(notesFor(6));
}

// ================= 7. RESULTS I: STATIC =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Results I: Planning the Route (50 Cities)");
  s.addChart(pres.charts.BAR, [{ name: "Route time (min)", labels: ["NN", "NN + 2-opt", "ACO", "ACO + 2-opt"], values: [109.07, 99.09, 96.61, 95.97] }], Object.assign({
    x: M, y: 1.25, w: 7.6, h: 5.5, barDir: "col", chartColors: [DARK], barGapWidthPct: 55,
    showTitle: true, title: "Mean route time, 20 stops (minutes)",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0",
    valAxisMinVal: 0, valAxisMaxVal: 120, valAxisMajorUnit: 20,
  }, CHART_TEXT));
  stat(s, 8.5, 1.25, 4.23, 1.7, "12.5 min", "ACO faster than NN (proven)");
  stat(s, 8.5, 3.15, 4.23, 1.7, "0.26%", "ACO above the true best, 8 stops");
  stat(s, 8.5, 5.05, 4.23, 1.7, "50 / 50", "Q-learning optimal at 8 stops; too big at 20", SAND);
  s.addNotes(notesFor(7));
}

// ================= 8. RESULTS II: ONE EVENT =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Results II: Re-planning After a Jam (50 Cities)");
  s.addChart(pres.charts.BAR, [{ name: "Minutes saved", labels: ["Re-route roads", "NN + 2-opt", "Fresh ACO", "Warm ACO", "Try all"], values: [3.58, 3.98, 4.10, 4.43, 4.88] }], Object.assign({
    x: M, y: 1.25, w: 7.6, h: 5.5, barDir: "bar", chartColors: [DARK], barGapWidthPct: 50,
    showTitle: true, title: "Minutes saved vs keeping the plan, 15 stops",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0",
    valAxisMinVal: 0, valAxisMaxVal: 6, valAxisMajorUnit: 2,
  }, CHART_TEXT));
  stat(s, 8.5, 1.25, 4.23, 1.7, "All proven", "every method beats keeping the plan");
  stat(s, 8.5, 3.15, 4.23, 1.7, "+0.3 min", "warm vs fresh ACO: could be luck", SAND);
  stat(s, 8.5, 5.05, 4.23, 1.7, "104.8 = 104.8", "perfect judge = try all (min)", GREY, 32);
  s.addNotes(notesFor(8));
}

// ================= 9. THE UNCERTAIN DAY =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "The Uncertain Day (30 Days per Size)");
  const w = W - 2 * M, h = w * 647 / 1968;
  s.addImage({ path: FIG("12_day_strategies.png"), x: M, y: 1.2, w, h });
  bullets(s, [
    ["Day: ", "1–3 jams that clear at unknown times + 1–3 new orders"],
    ["One fixed method: ", "a gamble, loses on 7–15 of 30 days"],
    ["Try all, keep the best: ", "≈ 2 min saved per day (proven)"],
  ], { x: M, y: 1.3 + h, w, h: 6.9 - 1.3 - h });
  s.addNotes(notesFor(9));
}

// ================= 10. LEARNING WHEN TO RE-PLAN =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Learning When to Re-plan");
  card(s, M, 1.25, 4.3, 2.55, SAND);
  txt(s, "Attempt 1: whole days", { x: M + 0.2, y: 1.35, w: 4, h: 0.5, bold: true, color: "8A5A00" });
  txt(s, "Lost ≈ 1 min/day. Days differ by 20–30 min; one decision ≈ 1 min", { x: M + 0.2, y: 1.9, w: 3.9, h: 1.8 });
  card(s, M, 4.0, 4.3, 2.75);
  txt(s, "Attempt 2: replay", { x: M + 0.2, y: 4.1, w: 4, h: 0.5, bold: true, color: DARK });
  txt(s, "Same day twice: re-plan vs keep. Difference = value of that decision", { x: M + 0.2, y: 4.65, w: 3.9, h: 2.0 });
  const iw = 7.65, ih = iw * 558 / 1191;
  s.addImage({ path: FIG("13_replay_decisions.png"), x: 5.1, y: 1.25, w: iw, h: ih });
  txt(s, "702 decisions: 639 no difference · 43 helped · 20 hurt", { x: 5.1, y: 1.4 + ih, w: iw, h: 0.9, bold: true, color: DARK });
  txt(s, "Learned: keep the plan when a jam has just started", { x: 5.1, y: 2.3 + ih, w: iw, h: 0.9, color: MUTED, italic: true });
  s.addNotes(notesFor(10));
}

// ================= 11. FINAL TEST =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Final Test on 30 Unseen Days");
  table(s, [
    ["Policy", "15 stops (min)", "25 stops (min)", "Re-plans / day"],
    ["Never re-plan", "102.49", "154.30", "0"],
    ["Try all, every change", "100.29", "152.34", "4.7–4.9"],
    ["Hand-written rule", "100.47", "152.74", "0.6"],
    ["RL attempt 1", "101.14", "153.30", "2.1"],
    ["RL replay rule", "100.28", "152.45", "3.0"],
  ], { x: M, y: 1.3, w: W - 2 * M, rowH: 0.62 }, [4.33, 2.6, 2.6, 2.6], 5);
  card(s, M, 5.2, W - 2 * M, 1.5, SAND);
  txt(s, [{ text: "Same driving time as \"try all\" with ≈ 40% fewer re-plans; ", options: { bold: true, color: "8A5A00" } },
          { text: "trained on 15 stops, works at 25" }],
    { x: M + 0.2, y: 5.25, w: W - 2 * M - 0.4, h: 1.4, valign: "middle" });
  s.addNotes(notesFor(11));
}

// ================= 12. STATISTICS =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Proving It: Statistical Testing");
  const ih = 5.55, iw = ih * 1612 / 1203;
  s.addImage({ path: FIG("15_statistical_tests.png"), x: M, y: 1.2, w: iw, h: ih });
  const x = M + iw + 0.3, w = W - M - x;
  stat(s, x, 1.2, w, 1.7, "8 → 30 days", "\"re-planning hurts\" flipped");
  stat(s, x, 3.1, w, 1.7, "Wilcoxon", "city by city: could it be luck?");
  stat(s, x, 5.0, w, 1.75, "Holm", "stricter for 45 tests", GREY);
  s.addNotes(notesFor(12));
}

// ================= 13. WHY NOT DEEP RL =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "Why We Did Not Use Deep RL");
  const reasons = [
    ["Route planning", "ACO already 0.26% from the best"],
    ["Decision layer", "27-row table works at any size (15 → 25 stops)"],
    ["Little left to gain", "91% of decisions make no difference"],
  ];
  reasons.forEach((r, i) => {
    const x = M + i * 4.1;
    card(s, x, 1.35, 3.85, 3.6);
    circle(s, String(i + 1), x + 0.25, 1.55, 0.7, AMBER);
    txt(s, r[0], { x: x + 0.25, y: 2.4, w: 3.4, h: 0.55, bold: true, color: DARK });
    txt(s, r[1], { x: x + 0.25, y: 3.0, w: 3.4, h: 1.85 });
  });
  card(s, M, 5.25, W - 2 * M, 1.45, GREY);
  txt(s, "Plus: needs a GPU, many training runs, hard to explain. Decision based on measurements",
    { x: M + 0.2, y: 5.3, w: W - 2 * M - 0.4, h: 1.35, valign: "middle" });
  s.addNotes(notesFor(13));
}

// ================= 14. CONCLUSION & FUTURE =================
{
  const s = pres.addSlide(); slideNo(s, PALE); s.background = { color: DARK };
  txt(s, "Conclusion and Future Scope", { x: M, y: 0.35, w: W - 2 * M, h: 0.75, fontSize: 36, bold: true, color: WHITE, valign: "middle" });
  [["12.5 min", "ACO faster than NN (20 stops)"], ["2.5–4.4", "minutes saved by re-planning"], ["−40%", "re-plans with the learned rule"]].forEach((st, i) => {
    const x = M + i * 4.1;
    txt(s, st[0], { x, y: 1.25, w: 3.8, h: 0.95, fontSize: 54, bold: true, color: GOLD });
    txt(s, st[1], { x, y: 2.2, w: 3.8, h: 0.9, color: WHITE });
  });
  bullets(s, [
    ["Lesson: ", "measure before building, test before claiming"],
    ["RL's role: ", "decide when to re-plan, not plan the route"],
    ["Future: ", "real maps, many vans, time windows, Deep RL at 100+ stops"],
  ], { x: M, y: 3.45, w: W - 2 * M, h: 3.0, color: WHITE }, GOLD);
  s.addNotes(notesFor(14));
}

// ================= 15. REFERENCES =================
{
  const s = pres.addSlide(); slideNo(s); title(s, "References");
  const refs = [
    "[1] G. B. Dantzig and J. H. Ramser, “The truck dispatching problem,” Manage. Sci., vol. 6, no. 1, 1959.",
    "[6] M. Dorigo, V. Maniezzo, and A. Colorni, “Ant system,” IEEE Trans. SMC-B, vol. 26, no. 1, 1996.",
    "[13] M. Guntsch and M. Middendorf, “Pheromone modification strategies … dynamic TSP,” EvoWorkshops, 2001.",
    "[15] C. J. C. H. Watkins and P. Dayan, “Q-learning,” Mach. Learn., vol. 8, 1992.",
    "[21] D. P. Bertsekas, J. N. Tsitsiklis, and C. Wu, “Rollout algorithms for combinatorial optimization,” J. Heuristics, 1997.",
    "[25] S. Holm, “A simple sequentially rejective multiple test procedure,” Scand. J. Stat., 1979.",
  ];
  txt(s, refs.map((r, i) => ({ text: r, options: { breakLine: i < refs.length - 1 } })), { x: M, y: 1.2, w: W - 2 * M, h: 5.5, paraSpaceAfter: 4 });
  txt(s, "Full list of 31 IEEE references in the final report", { x: M, y: 6.85, w: 10.5, h: 0.5, italic: true, color: MUTED });
  s.addNotes(notesFor(15));
}

// ---------------- speaker script (markdown) from the same notes ----------------
function writeScript() {
  const per = {};
  const toSec = (t) => { const [m, s] = t.split(":").map(Number); return m * 60 + s; };
  NOTES.forEach((e) => e.presenters.forEach((p) => { per[p] = (per[p] || 0) + toSec(e.time) / e.presenters.length; }));
  const fmt = (s) => Math.floor(s / 60) + ":" + String(Math.round(s % 60)).padStart(2, "0");
  const total = Object.values(per).reduce((a, b) => a + b, 0);
  let md = "# End-Sem Presentation: Speaker Script\n\n";
  md += "Generated by `build_endsem_slides.js` from `endsem_speaker_notes.json` (edit the JSON, then re-run `node build_endsem_slides.js`). ";
  md += "The same text is in each slide's speaker notes in `End_Sem_Presentation.pptx` (View → Notes). ";
  md += "Any member may be asked about any slide, so everyone should read `docs/END_SEM_STORY.md` in full.\n\n";
  md += "## Who presents what\n\n| Slide | Presenter | Time | Revise |\n|---|---|---|---|\n";
  NOTES.forEach((e) => { md += `| ${e.slide} ${e.title} | ${e.presenters.join(" + ")} | ${e.time} | ${e.backing} |\n`; });
  md += "\n**Time per member:** " + Object.keys(per).sort().map((p) => `${p} ${fmt(per[p])}`).join(" · ") + ` · **total about ${fmt(total)}**\n\n`;
  NOTES.forEach((e) => {
    md += `## Slide ${e.slide}: ${e.title}\n\n*Presenter: ${e.presenters.map((p) => ROLE[p]).join(" + ")} · ${e.time}*\n\n${e.script}\n\n`;
    if (e.questions.length) md += "**Likely questions**\n\n" + e.questions.map((q) => "- " + q).join("\n") + "\n\n";
  });
  fs.writeFileSync(path.join(__dirname, "END_SEM_SPEAKER_SCRIPT.md"), md);
}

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
  const out = path.join(__dirname, "End_Sem_Presentation.pptx");
  fs.writeFileSync(out, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  writeScript();
  if (process.env.CHECK) fs.writeFileSync(process.env.CHECK, JSON.stringify(LAYOUT));
  console.log("wrote", out, "and END_SEM_SPEAKER_SCRIPT.md");
});
