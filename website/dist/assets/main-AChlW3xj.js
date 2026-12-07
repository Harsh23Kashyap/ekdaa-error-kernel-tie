(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const a of document.querySelectorAll('link[rel="modulepreload"]'))e(a);new MutationObserver(a=>{for(const o of a)if(o.type==="childList")for(const d of o.addedNodes)d.tagName==="LINK"&&d.rel==="modulepreload"&&e(d)}).observe(document,{childList:!0,subtree:!0});function r(a){const o={};return a.integrity&&(o.integrity=a.integrity),a.referrerPolicy&&(o.referrerPolicy=a.referrerPolicy),a.crossOrigin==="use-credentials"?o.credentials="include":a.crossOrigin==="anonymous"?o.credentials="omit":o.credentials="same-origin",o}function e(a){if(a.ep)return;a.ep=!0;const o=r(a);fetch(a.href,o)}})();async function j(){const n=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!n.ok)throw new Error(`HTTP ${n.status}`);const t=await n.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}function D(n,t){try{const r=localStorage.getItem(n);if(!r)return t;const e=JSON.parse(r);return typeof e=="object"&&e!==null?{...t,...e}:t}catch{return t}}function N(n,t){try{localStorage.setItem(n,JSON.stringify(t))}catch{}}const A=window.matchMedia("(prefers-reduced-motion: reduce)");class q{constructor(t,r,e,a){this.steps=t,this.intervalMs=r,this.onStep=e,this.onState=a,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(A.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}function O(n,t,r,e){const a={schema:1,package_version:r.package_version,data_sha256:r.data_sha256,claim_ids:e,exported_at:new Date().toISOString(),...t},o=new Blob([JSON.stringify(a,null,1)],{type:"application/json"}),d=document.createElement("a");d.href=URL.createObjectURL(o),d.download=n,d.click(),URL.revokeObjectURL(d.href)}const T="ekdaa-kernels-bench",f=document.querySelector("#status"),_=document.querySelector("#error"),l=document.querySelector("#app"),E=n=>n.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]),k=(n,t=2)=>(n<0?"-":"")+Math.abs(n).toFixed(t),v=(n,t=2)=>(n>0?"+":"")+k(n,t);function R(n){const t=n.seeds;if(!Array.isArray(t)||t.length===0)throw new Error("no seed records");const r=s=>{const i=n.claims.find(h=>h.id===s);if(!i)throw new Error(`missing claim ${s}`);return i},e=(s,i)=>E(r(s).display_values[i]),a=s=>`<span class="cid">${s}</span>`,o=t[0];l.innerHTML=`
  <section class="sheet" aria-labelledby="q">
    <div class="sheet-text">
      <h1 id="q">Do EKDAA's error kernels need to start as a copy of the forward weights?</h1>
      <p class="lede">EKDAA trains image networks without backpropagation: each layer passes its error backward through its own error kernel E instead of the transposed forward weights. The paper describes E as starting random; the released code starts it as that transpose ${a("C1")}.</p>
      <h2 class="h-small">What the paper reported, full Fashion-MNIST</h2>
      <p>Test accuracy ${e("C8",0)} ± ${e("C8",1)} for EKDAA and ${e("C8",2)} ± ${e("C8",3)} for backpropagation, over ${e("C8",4)} trials: the two methods at parity ${a("C8")}.</p>
      <h2 class="h-small">What our sealed test found, reduced setup, ${e("C2",0)} seeds</h2>
      <p>Tied E minus independent E averaged ${e("C2",1)} points, 95% interval [${e("C2",3)}, ${e("C2",4)}]. Under the sealed rule this is inconclusive ${a("C2")}. The clean rerun did not match ${a("C11")}.</p>
      <p class="control">Control: the two arms did differ as intended. Mean cosine between E and the transposed weights on the ${e("C7",0)} lower layers ended at ${e("C7",1)} tied and ${e("C7",2)} independent ${a("C7")}.</p>
      <p><a class="button primary" href="#bench">Inspect a seed in the bench</a></p>
    </div>
    <figure class="swatch" aria-labelledby="swatch-cap">
      <figcaption id="swatch-cap">Saved example: seed ${o.seed}, reduced setup, test accuracy %</figcaption>
      ${M(o)}
      <p class="swatch-foot">Tied minus independent: <span class="num">${v(o.tied_minus_independent)}</span> points</p>
    </figure>
  </section>

  <section aria-labelledby="paper">
    <h2 id="paper">The paper: training image networks without backpropagation</h2>
    <p>Zee, Ororbia, Mali and Nwogu (TMLR) propose error kernel driven activation alignment (EKDAA). In plain terms, each convolutional layer keeps a second set of filters, the error kernels E. The error signal travels backward through E rather than through the transposed forward weights that backpropagation uses, and E is itself updated during training.</p>
    <p>On Fashion-MNIST the paper reports EKDAA at ${e("C8",0)} ± ${e("C8",1)} and backpropagation at ${e("C8",2)} ± ${e("C8",3)} test accuracy over ${e("C8",4)} trials ${a("C8")}.</p>
    <p>Reading the released code, we found that each E is set to the transpose of its forward weights when the layer is built, while Section ${e("C1",0)} of the paper describes E as Glorot-random ${a("C1")}. That gap is the question this study tests.</p>
  </section>

  <section aria-labelledby="repro">
    <h2 id="repro">What we reproduced, and how close we came</h2>
    <p>We ran the released code in a smaller setup than the paper: ${e("C9",0)} training images instead of ${e("C9",1)}, ${e("C9",2)} epochs instead of ${e("C9",3)}, dropout ${e("C9",4)} instead of ${e("C9",5)} and ${e("C9",6)}, TensorFlow ${e("C9",7)} on CPU ${a("C9")}. This is not a test of the paper's result.</p>
    <p>Not close. The development baseline was outside tolerance: backpropagation ${e("C10",0)}, tied EKDAA ${e("C10",1)} over ${e("C10",2)} seeds, a ${e("C10",3)}-point gap against a ${e("C10",4)}-point band ${a("C10")}.</p>
    <p>The clean rerun did not match: it stopped after ${e("C11",0)} of ${e("C11",1)} runs, and all ${e("C11",0)} differ from the sealed run by more than ${e("C11",2)} points (largest ${e("C11",3)}) ${a("C11")}. Per-run accuracy was not reproducible across processes here, so the numbers below are one sealed run, not a fresh reproduction.</p>
    <h3>Reduced setup: backpropagation against both EKDAA arms, ${e("C5",0)} seeds</h3>
    <dl class="pair-list">
      <dt>Backpropagation</dt><dd class="num">${e("C5",1)}%</dd>
      <dt>EKDAA, tied E (released code)</dt><dd class="num">${e("C5",2)}%</dd>
      <dt>EKDAA, independent E (paper text)</dt><dd class="num">${e("C5",3)}%</dd>
    </dl>
    <p>In this smaller setup backpropagation led tied E by ${e("C6",0)} points [${e("C6",1)}, ${e("C6",2)}] and independent E by ${e("C6",3)} points [${e("C6",4)}, ${e("C6",5)}] ${a("C6")}. The paper's parity was measured with six times the data and ten times the epochs, so this is a difference in setup ${a("C9")}.</p>
  </section>

  <section aria-labelledby="ext">
    <h2 id="ext">Our extension: tied against independent error kernels, ${e("C2",0)} seeds</h2>
    <p>Same reduced setup, same seeds, one change: E starts as the transpose of the forward weights (tied, as released) or as independent Glorot-random filters (as the paper text says). The protocol was sealed before the run.</p>
    <figure class="tape-figure">
      <figcaption id="tape-cap">Tied minus independent test accuracy, one notch per seed, points. Band: 95% interval [${e("C2",3)}, ${e("C2",4)}]; brass tick: mean ${e("C2",1)}; dashed: margin ${e("C3",0)}.</figcaption>
      <div class="scroll-region" role="region" aria-labelledby="tape-cap" tabindex="0">${K(t,Number(r("C2").display_values[3]),Number(r("C2").display_values[4]),Number(r("C2").display_values[1]),Number(r("C3").display_values[0]))}</div>
    </figure>
    <p>The interval crosses the ${e("C3",0)}-point margin bound, and its half-width of ${e("C3",1)} points misses the ${e("C3",2)}-point precision floor ${a("C3")}. Independent E scored higher on ${e("C4",0)} of ${e("C4",1)} seeds ${a("C4")}, so the point estimate leans toward the paper's description, but the test does not settle it.</p>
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
      <p>Each run trains one network on the same ${e("C9",0)} training images and scores all Fashion-MNIST test images. The seed is the unit of analysis; the primary endpoint is the paired difference, tied minus independent, with a t interval ${a("C2")}. Limits: one dataset, one network, one learning rate, reduced scale, and run-to-run variation within a seed large enough that the rerun differed by up to ${e("C11",3)} points ${a("C11")}.</p>
    </details>
    <details><summary>Evidence behind each number</summary>
      <ul class="claims">${n.claims.map(s=>`<li><span class="cid">${E(s.id)}</span> ${E(s.text)}</li>`).join("")}</ul>
      <p class="muted">Data hash <code class="hash">${E(n.data_sha256)}</code></p>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Paper: Zee, Ororbia, Mali and Nwogu, A Robust Backpropagation-Free Framework for Images, TMLR, <a href="https://arxiv.org/abs/2206.01820v2">arXiv record</a>.</li>
        <li>Code: <a href="https://github.com/tzee/EKDAA-Release">EKDAA-Release</a>, MIT license.</li>
        <li>Data: <a href="https://github.com/zalandoresearch/fashion-mnist">Fashion-MNIST</a>, MIT license.</li>
        <li>Design review list: Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;const d=l.querySelector("#seed-a"),w=l.querySelector("#seed-b"),x=t.map(s=>`<option value="${s.seed}">${s.seed}</option>`).join("");d.innerHTML=x,w.innerHTML=x;const g=s=>t.some(i=>i.seed===s),y=D(T,{a:t[0].seed,b:t[1%t.length].seed});d.value=String(g(y.a)?y.a:t[0].seed),w.value=String(g(y.b)?y.b:t[1%t.length].seed);const $=s=>t.find(i=>String(i.seed)===s.value),b=()=>{const s=$(d),i=$(w);l.querySelector("#compare").innerHTML=[s,i].map((u,I)=>`
      <article class="card${I===0?" is-a":""}" aria-label="Seed ${u.seed}">
        <h3>Seed ${u.seed}</h3>
        ${M(u)}
        <dl class="pair-list small">
          <dt>Tied minus independent</dt><dd class="num">${v(u.tied_minus_independent)} points</dd>
          <dt>Backpropagation minus tied</dt><dd class="num">${v(u.bp-u.tied)} points</dd>
          <dt>Cosine, E against transposed weights</dt><dd class="num">${k(u.cos_tied,3)} tied, ${k(u.cos_independent,3)} independent</dd>
        </dl>
      </article>`).join("");const h=s.tied_minus_independent-i.tied_minus_independent;l.querySelector("#result").textContent=`Seed ${s.seed}: tied minus independent ${v(s.tied_minus_independent)} points; seed ${i.seed}: ${v(i.tied_minus_independent)} points; difference between seeds ${v(h)} points.`,l.querySelectorAll(".notch-mark").forEach(u=>u.classList.toggle("on",u.dataset.seed===String(s.seed))),N(T,{a:s.seed,b:i.seed})};d.addEventListener("change",b),w.addEventListener("change",b),b();const c=l.querySelector("#play"),C=l.querySelector("#pause"),S=l.querySelector("#playstate"),p=new q(t.length,700,s=>{d.value=String(t[s].seed),b()},s=>{S.textContent=s}),m=()=>{const s=A.matches;c.hidden=s,C.hidden=s,S.hidden=s,l.querySelector("#motion-note").hidden=!s};m(),A.addEventListener("change",()=>{p.pause(),m()}),c.addEventListener("click",()=>{d.value===String(t[t.length-1].seed)?p.jump(0):p.jump(t.findIndex(s=>String(s.seed)===d.value)),p.play()}),C.addEventListener("click",()=>p.pause()),l.querySelector("#export").addEventListener("click",()=>{const s=$(d),i=$(w);O(`ekdaa-kernels-seeds-${s.seed}-${i.seed}.json`,{kind:"seed-comparison",setup:"reduced Fashion-MNIST setup, sealed extension run",seeds:[s,i]},n,["C2","C5","C7","C11"])})}function M(n){return`<dl class="pair-list swatch-rows">${[["Backpropagation",n.bp],["EKDAA, tied E",n.tied],["EKDAA, independent E",n.independent]].map(([r,e])=>`<dt>${r}</dt><dd class="num">${k(e)}</dd>`).join("")}</dl>`}function K(n,t,r,e,a){const x=12+n.length*18+40,g=64,y=624,$=-6,b=2,c=s=>g+(s-$)/(b-$)*(y-g),C=[];for(let s=$;s<=b;s+=.5){const i=Number.isInteger(s),h=12+n.length*18+6;C.push(`<line class="tick" x1="${c(s)}" x2="${c(s)}" y1="${h}" y2="${h+(i?10:5)}"/>`),i&&C.push(`<text class="axis" x="${c(s)}" y="${h+24}" text-anchor="middle">${s}</text>`)}const S=n.map((s,i)=>{const h=12+i*18+9;return`<text class="axis" x="${g-10}" y="${h+4}" text-anchor="end">${s.seed}</text>
      <line class="notch-mark" data-seed="${s.seed}" x1="${c(s.tied_minus_independent)}" x2="${c(s.tied_minus_independent)}" y1="${h-6}" y2="${h+6}"/>`}).join(""),p=12,m=n.length*18;return`<svg class="tape" viewBox="0 0 640 ${x}" width="640" height="${x}" role="img" aria-label="Paired differences for ${n.length} seeds; mean ${e}, interval ${t} to ${r}, margin ${a}">
    <rect class="band" x="${c(t)}" y="${p}" width="${c(r)-c(t)}" height="${m}"/>
    <line class="zero" x1="${c(0)}" x2="${c(0)}" y1="${p}" y2="${p+m}"/>
    <line class="margin" x1="${c(a)}" x2="${c(a)}" y1="${p}" y2="${p+m}"/>
    <line class="mean" x1="${c(e)}" x2="${c(e)}" y1="${p-6}" y2="${p+m+6}"/>
    <line class="rule" x1="${g}" x2="${y}" y1="${12+m+6}" y2="${12+m+6}"/>
    ${C.join("")}${S}
  </svg>`}async function L(){f.setAttribute("aria-busy","true"),f.textContent="Loading saved results",f.hidden=!1,_.hidden=!0,l.hidden=!0;try{const n=await j();R(n),l.hidden=!1,l.setAttribute("data-ready",""),f.setAttribute("aria-busy","false"),f.textContent="Saved results loaded",f.hidden=!0}catch{f.setAttribute("aria-busy","false"),f.textContent="",_.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{L()});L();
