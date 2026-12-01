// Cracked Code site: copy buttons, the terminal playback, the benchmark switcher, install tabs, reveal on scroll.
// Everything is readable without this file; it only adds motion and interaction.
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
document.documentElement.classList.add("js");

// Copy: the button copies data-copy's target, or the <code> next to it.
document.querySelectorAll(".copy").forEach((btn) => {
  btn.setAttribute("aria-live", "polite");
  btn.addEventListener("click", async () => {
    const el = btn.dataset.copy ? document.querySelector(btn.dataset.copy) : btn.parentElement.querySelector("code");
    const text = el.textContent.trim();
    try { await navigator.clipboard.writeText(text); }
    catch {
      const t = Object.assign(document.createElement("textarea"), { value: text });
      document.body.append(t); t.select(); document.execCommand("copy"); t.remove();
    }
    btn.textContent = "Copied ✓"; btn.classList.add("done");
    setTimeout(() => { btn.textContent = "Copy"; btn.classList.remove("done"); }, 1800);
  });
});

// Terminal: show the session line by line, typing the first line, once it scrolls into view.
const term = document.getElementById("term");
if (term && !still) {
  const lines = [...term.querySelectorAll(".l")];
  const first = lines[0];
  const firstHTML = first.innerHTML;
  const typed = " add a --verbose flag to cli.py and test it";
  const delays = [0, 700, 500, 450, 900, 120, 350, 250, 120, 500];
  let timers = [];
  const sleep = (ms) => new Promise((r) => timers.push(setTimeout(r, ms)));
  async function play() {
    timers.forEach(clearTimeout); timers = [];
    lines.forEach((l) => l.classList.add("hide"));
    first.classList.remove("hide");
    first.innerHTML = '<span class="g b">&gt;_</span><span class="t"></span>';
    const out = first.querySelector(".t");
    out.classList.add("caret");
    await sleep(400);
    for (const ch of typed) { out.textContent += ch; await sleep(28); }
    await sleep(350);
    out.classList.remove("caret");
    first.innerHTML = firstHTML;
    for (let i = 1; i < lines.length; i++) { await sleep(delays[i]); lines[i].classList.remove("hide"); }
  }
  new IntersectionObserver((entries, obs) => {
    if (entries[0].isIntersecting) { play(); obs.disconnect(); }
  }, { threshold: 0.35 }).observe(term);
  document.querySelector(".replay").addEventListener("click", play);
} else {
  document.querySelector(".replay")?.remove();
}

// Benchmarks: switch model; bar widths are relative to the slowest harness; a null row (harness not run) hides its bar.
const DATA = {
  local: { rows: [[294, "192k"], [569, "1.03M"], [666, "765k"], [763, "1.75M"]], note: "<b>2.60× faster</b> than Qwen Code, <b>2.27×</b> faster than Pi, <b>1.94×</b> faster than Claude Code." },
  swift: { rows: [[138, "143k"], [375, "1.17M"], [347, "620k"], [465, "1.64M"]], note: "<b>3.36× faster</b> than Qwen Code, <b>2.71×</b> faster than Claude Code, <b>2.51×</b> faster than Pi. 138 s for all 11 tasks." },
  ds: { rows: [[45, "137k"], [106, "1.16M"], [122, "454k"], [116, "1.36M"]], note: "<b>2.71× faster</b> than Pi, <b>2.56×</b> faster than Qwen Code, <b>2.36×</b> faster than Claude Code. 45 s for all 11 tasks." },
};
const bars = [...document.querySelectorAll("#chart .bar")];
document.querySelectorAll(".seg button").forEach((b) => b.addEventListener("click", () => {
  document.querySelectorAll(".seg button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
  const d = DATA[b.dataset.set];
  const max = Math.max(...d.rows.filter(Boolean).map((r) => r[0]));
  d.rows.forEach((r, i) => {
    bars[i].hidden = !r;
    if (!r) return;
    const [s, tok] = r;
    bars[i].querySelector(".fill").style.setProperty("--w", `${Math.round((s / max) * 100)}%`);
    bars[i].querySelector(".t").textContent = `${s} s`;
    bars[i].querySelector(".tok").textContent = `${tok} tok`;
  });
  document.getElementById("callout").innerHTML = d.note;
}));

// Install tabs (arrow keys move between them, as a tablist should).
const tabs = [...document.querySelectorAll('[role="tab"]')];
function pick(tab) {
  tabs.forEach((t) => {
    const on = t === tab;
    t.setAttribute("aria-selected", String(on)); t.tabIndex = on ? 0 : -1;
    document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
  });
}
tabs.forEach((t, i) => {
  t.addEventListener("click", () => pick(t));
  t.addEventListener("keydown", (e) => {
    const n = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
    if (n) { const next = tabs[(i + n + tabs.length) % tabs.length]; pick(next); next.focus(); }
  });
});
if (/Windows/.test(navigator.userAgent)) pick(document.getElementById("t-win"));

// Reveal sections as they scroll in.
if (!still && "IntersectionObserver" in window) {
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { threshold: 0.12 });
  document.querySelectorAll(".stats, .block > *").forEach((el) => { el.classList.add("reveal"); io.observe(el); });
}
