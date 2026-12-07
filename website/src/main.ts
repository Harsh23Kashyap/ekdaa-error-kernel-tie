import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface SeedRecord {
  seed: number;
  bp: number;
  tied: number;
  independent: number;
  tied_minus_independent: number;
  cos_tied: number;
  cos_independent: number;
  run_sha256: Record<string, string>;
}

const PREF_KEY = "ekdaa-kernels-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const fmt = (n: number, d = 2) => (n < 0 ? "-" : "") + Math.abs(n).toFixed(d);
const signed = (n: number, d = 2) => (n > 0 ? "+" : "") + fmt(n, d);

function render(data: StudyData): void {
  const seeds = data.seeds as SeedRecord[];
  if (!Array.isArray(seeds) || seeds.length === 0) throw new Error("no seed records");
  const claim = (id: string) => {
    const c = data.claims.find((x) => x.id === id);
    if (!c) throw new Error(`missing claim ${id}`);
    return c;
  };
  const v = (id: string, i: number) => esc(claim(id).display_values[i]);
  const cite = (id: string) => `<span class="cid">${id}</span>`;
  const first = seeds[0];

  app.innerHTML = `
  <section class="sheet" aria-labelledby="q">
    <div class="sheet-text">
      <h1 id="q">Do EKDAA's error kernels need to start as a copy of the forward weights?</h1>
      <p class="lede">EKDAA trains image networks without backpropagation: each layer passes its error backward through its own error kernel E instead of the transposed forward weights. The paper describes E as starting random; the released code starts it as that transpose ${cite("C1")}.</p>
      <h2 class="h-small">What the paper reported, full Fashion-MNIST</h2>
      <p>Test accuracy ${v("C8", 0)} ± ${v("C8", 1)} for EKDAA and ${v("C8", 2)} ± ${v("C8", 3)} for backpropagation, over ${v("C8", 4)} trials: the two methods at parity ${cite("C8")}.</p>
      <h2 class="h-small">What our sealed test found, reduced setup, ${v("C2", 0)} seeds</h2>
      <p>Tied E minus independent E averaged ${v("C2", 1)} points, 95% interval [${v("C2", 3)}, ${v("C2", 4)}]. Under the sealed rule this is inconclusive ${cite("C2")}. The clean rerun did not match ${cite("C11")}.</p>
      <p class="control">Control: the two arms did differ as intended. Mean cosine between E and the transposed weights on the ${v("C7", 0)} lower layers ended at ${v("C7", 1)} tied and ${v("C7", 2)} independent ${cite("C7")}.</p>
      <p><a class="button primary" href="#bench">Inspect a seed in the bench</a></p>
    </div>
    <figure class="swatch" aria-labelledby="swatch-cap">
      <figcaption id="swatch-cap">Saved example: seed ${first.seed}, reduced setup, test accuracy %</figcaption>
      ${swatchRows(first)}
      <p class="swatch-foot">Tied minus independent: <span class="num">${signed(first.tied_minus_independent)}</span> points</p>
    </figure>
  </section>

  <section aria-labelledby="paper">
    <h2 id="paper">The paper: training image networks without backpropagation</h2>
    <p>Zee, Ororbia, Mali and Nwogu (TMLR) propose error kernel driven activation alignment (EKDAA). In plain terms, each convolutional layer keeps a second set of filters, the error kernels E. The error signal travels backward through E rather than through the transposed forward weights that backpropagation uses, and E is itself updated during training.</p>
    <p>On Fashion-MNIST the paper reports EKDAA at ${v("C8", 0)} ± ${v("C8", 1)} and backpropagation at ${v("C8", 2)} ± ${v("C8", 3)} test accuracy over ${v("C8", 4)} trials ${cite("C8")}.</p>
    <p>Reading the released code, we found that each E is set to the transpose of its forward weights when the layer is built, while Section ${v("C1", 0)} of the paper describes E as Glorot-random ${cite("C1")}. That gap is the question this study tests.</p>
  </section>

  <section aria-labelledby="repro">
    <h2 id="repro">What we reproduced, and how close we came</h2>
    <p>We ran the released code in a smaller setup than the paper: ${v("C9", 0)} training images instead of ${v("C9", 1)}, ${v("C9", 2)} epochs instead of ${v("C9", 3)}, dropout ${v("C9", 4)} instead of ${v("C9", 5)} and ${v("C9", 6)}, TensorFlow ${v("C9", 7)} on CPU ${cite("C9")}. This is not a test of the paper's result.</p>
    <p>Not close. The development baseline was outside tolerance: backpropagation ${v("C10", 0)}, tied EKDAA ${v("C10", 1)} over ${v("C10", 2)} seeds, a ${v("C10", 3)}-point gap against a ${v("C10", 4)}-point band ${cite("C10")}.</p>
    <p>The clean rerun did not match: it stopped after ${v("C11", 0)} of ${v("C11", 1)} runs, and all ${v("C11", 0)} differ from the sealed run by more than ${v("C11", 2)} points (largest ${v("C11", 3)}) ${cite("C11")}. Per-run accuracy was not reproducible across processes here, so the numbers below are one sealed run, not a fresh reproduction.</p>
    <h3>Reduced setup: backpropagation against both EKDAA arms, ${v("C5", 0)} seeds</h3>
    <dl class="pair-list">
      <dt>Backpropagation</dt><dd class="num">${v("C5", 1)}%</dd>
      <dt>EKDAA, tied E (released code)</dt><dd class="num">${v("C5", 2)}%</dd>
      <dt>EKDAA, independent E (paper text)</dt><dd class="num">${v("C5", 3)}%</dd>
    </dl>
    <p>In this smaller setup backpropagation led tied E by ${v("C6", 0)} points [${v("C6", 1)}, ${v("C6", 2)}] and independent E by ${v("C6", 3)} points [${v("C6", 4)}, ${v("C6", 5)}] ${cite("C6")}. The paper's parity was measured with six times the data and ten times the epochs, so this is a difference in setup ${cite("C9")}.</p>
  </section>

  <section aria-labelledby="ext">
    <h2 id="ext">Our extension: tied against independent error kernels, ${v("C2", 0)} seeds</h2>
    <p>Same reduced setup, same seeds, one change: E starts as the transpose of the forward weights (tied, as released) or as independent Glorot-random filters (as the paper text says). The protocol was sealed before the run.</p>
    <figure class="tape-figure">
      <figcaption id="tape-cap">Tied minus independent test accuracy, one notch per seed, points. Band: 95% interval [${v("C2", 3)}, ${v("C2", 4)}]; brass tick: mean ${v("C2", 1)}; dashed: margin ${v("C3", 0)}.</figcaption>
      <div class="scroll-region" role="region" aria-labelledby="tape-cap" tabindex="0">${tape(seeds, Number(claim("C2").display_values[3]), Number(claim("C2").display_values[4]), Number(claim("C2").display_values[1]), Number(claim("C3").display_values[0]))}</div>
    </figure>
    <p>The interval crosses the ${v("C3", 0)}-point margin bound, and its half-width of ${v("C3", 1)} points misses the ${v("C3", 2)}-point precision floor ${cite("C3")}. Independent E scored higher on ${v("C4", 0)} of ${v("C4", 1)} seeds ${cite("C4")}, so the point estimate leans toward the paper's description, but the test does not settle it.</p>
  </section>

  <section id="bench" aria-labelledby="bench-h" class="bench">
    <h2 id="bench-h">Seed bench: compare two sealed runs, reduced setup</h2>
    <p>Pick a seed to see its three runs, then a second seed to compare. The export records both seeds with the hash of each run file and of this page's data.</p>
    <div class="controls">
      <label>Seed <select id="seed-a"></select></label>
      <label>Compare with <select id="seed-b"></select></label>
      <button id="play" type="button">Step through seeds</button>
      <button id="pause" type="button">Pause</button>
      <span id="playstate" class="muted" aria-live="polite">paused</span>
    </div>
    <p id="motion-note" class="muted" hidden>Reduced motion is on, so stepping is off. Use the seed menu instead.</p>
    <div class="stack-grid" id="compare"></div>
    <p id="result" class="result" aria-live="polite"></p>
    <p><button id="export" type="button" class="primary">Export this comparison (JSON)</button></p>
    <p class="muted">Check an export with <code>python3 website/tools/check_export.py &lt;file&gt;</code>.</p>
  </section>

  <section aria-labelledby="more">
    <h2 id="more">Methods, evidence and sources</h2>
    <details><summary>Methods and limits</summary>
      <p>Each run trains one network on the same ${v("C9", 0)} training images and scores all Fashion-MNIST test images. The seed is the unit of analysis; the primary endpoint is the paired difference, tied minus independent, with a t interval ${cite("C2")}. Limits: one dataset, one network, one learning rate, reduced scale, and run-to-run variation within a seed large enough that the rerun differed by up to ${v("C11", 3)} points ${cite("C11")}.</p>
    </details>
    <details><summary>Evidence behind each number</summary>
      <ul class="claims">${data.claims.map((c) => `<li><span class="cid">${esc(c.id)}</span> ${esc(c.text)}</li>`).join("")}</ul>
      <p class="muted">Data hash <code class="hash">${esc(data.data_sha256)}</code></p>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Paper: Zee, Ororbia, Mali and Nwogu, A Robust Backpropagation-Free Framework for Images, TMLR, <a href="https://arxiv.org/abs/2206.01820v2">arXiv record</a>.</li>
        <li>Code: <a href="https://github.com/tzee/EKDAA-Release">EKDAA-Release</a>, MIT license.</li>
        <li>Data: <a href="https://github.com/zalandoresearch/fashion-mnist">Fashion-MNIST</a>, MIT license.</li>
        <li>Design review list: Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;

  const selA = app.querySelector<HTMLSelectElement>("#seed-a")!;
  const selB = app.querySelector<HTMLSelectElement>("#seed-b")!;
  const opts = seeds.map((s) => `<option value="${s.seed}">${s.seed}</option>`).join("");
  selA.innerHTML = opts;
  selB.innerHTML = opts;
  const valid = (n: unknown) => seeds.some((s) => s.seed === n);
  const prefs = readPrefs(PREF_KEY, { a: seeds[0].seed, b: seeds[1 % seeds.length].seed });
  selA.value = String(valid(prefs.a) ? prefs.a : seeds[0].seed);
  selB.value = String(valid(prefs.b) ? prefs.b : seeds[1 % seeds.length].seed);

  const get = (sel: HTMLSelectElement) => seeds.find((s) => String(s.seed) === sel.value)!;
  const update = () => {
    const a = get(selA), b = get(selB);
    app.querySelector("#compare")!.innerHTML = [a, b].map((s, i) => `
      <article class="card${i === 0 ? " is-a" : ""}" aria-label="Seed ${s.seed}">
        <h3>Seed ${s.seed}</h3>
        ${swatchRows(s)}
        <dl class="pair-list small">
          <dt>Tied minus independent</dt><dd class="num">${signed(s.tied_minus_independent)} points</dd>
          <dt>Backpropagation minus tied</dt><dd class="num">${signed(s.bp - s.tied)} points</dd>
          <dt>Cosine, E against transposed weights</dt><dd class="num">${fmt(s.cos_tied, 3)} tied, ${fmt(s.cos_independent, 3)} independent</dd>
        </dl>
      </article>`).join("");
    const d = a.tied_minus_independent - b.tied_minus_independent;
    app.querySelector("#result")!.textContent = `Seed ${a.seed}: tied minus independent ${signed(a.tied_minus_independent)} points; seed ${b.seed}: ${signed(b.tied_minus_independent)} points; difference between seeds ${signed(d)} points.`;
    app.querySelectorAll<SVGElement>(".notch-mark").forEach((el) => el.classList.toggle("on", el.dataset.seed === String(a.seed)));
    writePrefs(PREF_KEY, { a: a.seed, b: b.seed });
  };
  selA.addEventListener("change", update);
  selB.addEventListener("change", update);
  update();

  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const pb = new Playback(seeds.length, 700, (i) => { selA.value = String(seeds[i].seed); update(); }, (s) => { playState.textContent = s; });
  const applyMotion = () => {
    const reduce = reducedMotion.matches;
    playBtn.hidden = reduce;
    pauseBtn.hidden = reduce;
    playState.hidden = reduce;
    app.querySelector<HTMLElement>("#motion-note")!.hidden = !reduce;
  };
  applyMotion();
  reducedMotion.addEventListener("change", () => { pb.pause(); applyMotion(); });
  playBtn.addEventListener("click", () => { if (selA.value === String(seeds[seeds.length - 1].seed)) pb.jump(0); else pb.jump(seeds.findIndex((s) => String(s.seed) === selA.value)); pb.play(); });
  pauseBtn.addEventListener("click", () => pb.pause());

  app.querySelector("#export")!.addEventListener("click", () => {
    const a = get(selA), b = get(selB);
    downloadJson(`ekdaa-kernels-seeds-${a.seed}-${b.seed}.json`, { kind: "seed-comparison", setup: "reduced Fashion-MNIST setup, sealed extension run", seeds: [a, b] }, data, ["C2", "C5", "C7", "C11"]);
  });
}

function swatchRows(s: SeedRecord): string {
  const rows: [string, number][] = [["Backpropagation", s.bp], ["EKDAA, tied E", s.tied], ["EKDAA, independent E", s.independent]];
  return `<dl class="pair-list swatch-rows">${rows.map(([k, val]) => `<dt>${k}</dt><dd class="num">${fmt(val)}</dd>`).join("")}</dl>`;
}

function tape(seeds: SeedRecord[], lo: number, hi: number, mean: number, margin: number): string {
  const W = 640, rowH = 18, top = 12, H = top + seeds.length * rowH + 40, x0 = 64, x1 = W - 16, min = -6, max = 2;
  const x = (val: number) => x0 + ((val - min) / (max - min)) * (x1 - x0);
  const ticks: string[] = [];
  for (let t = min; t <= max; t += 0.5) {
    const major = Number.isInteger(t);
    const ty = top + seeds.length * rowH + 6;
    ticks.push(`<line class="tick" x1="${x(t)}" x2="${x(t)}" y1="${ty}" y2="${ty + (major ? 10 : 5)}"/>`);
    if (major) ticks.push(`<text class="axis" x="${x(t)}" y="${ty + 24}" text-anchor="middle">${t}</text>`);
  }
  const rows = seeds.map((s, i) => {
    const cy = top + i * rowH + rowH / 2;
    return `<text class="axis" x="${x0 - 10}" y="${cy + 4}" text-anchor="end">${s.seed}</text>
      <line class="notch-mark" data-seed="${s.seed}" x1="${x(s.tied_minus_independent)}" x2="${x(s.tied_minus_independent)}" y1="${cy - 6}" y2="${cy + 6}"/>`;
  }).join("");
  const bandTop = top, bandH = seeds.length * rowH;
  return `<svg class="tape" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Paired differences for ${seeds.length} seeds; mean ${mean}, interval ${lo} to ${hi}, margin ${margin}">
    <rect class="band" x="${x(lo)}" y="${bandTop}" width="${x(hi) - x(lo)}" height="${bandH}"/>
    <line class="zero" x1="${x(0)}" x2="${x(0)}" y1="${bandTop}" y2="${bandTop + bandH}"/>
    <line class="margin" x1="${x(margin)}" x2="${x(margin)}" y1="${bandTop}" y2="${bandTop + bandH}"/>
    <line class="mean" x1="${x(mean)}" x2="${x(mean)}" y1="${bandTop - 6}" y2="${bandTop + bandH + 6}"/>
    <line class="rule" x1="${x0}" x2="${x1}" y1="${top + bandH + 6}" y2="${top + bandH + 6}"/>
    ${ticks.join("")}${rows}
  </svg>`;
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = await loadData();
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
