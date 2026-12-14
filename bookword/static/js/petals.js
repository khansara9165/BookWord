// Falling cherry-blossom petals, with an on/off switch in the footer.
// The choice is remembered with localStorage.
(function () {
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const toggle = document.getElementById("petalToggle");
  const PETAL_COUNT = 16;
  let layer = null;

  function makePetals() {
    layer = document.createElement("div");
    layer.className = "petal-layer";
    layer.setAttribute("aria-hidden", "true");
    for (let i = 0; i < PETAL_COUNT; i++) {
      const p = document.createElement("span");
      p.className = "petal";
      p.style.left = Math.random() * 100 + "vw";
      p.style.setProperty("--size", 9 + Math.random() * 10 + "px");
      p.style.setProperty("--dur", 10 + Math.random() * 10 + "s");
      p.style.setProperty("--delay", -Math.random() * 20 + "s");   // start mid-fall
      p.style.setProperty("--sway", (Math.random() > .5 ? 1 : -1) * (30 + Math.random() * 70) + "px");
      p.style.opacity = .5 + Math.random() * .45;
      layer.appendChild(p);
    }
    document.body.appendChild(layer);
  }

  function setPetals(on) {
    if (on && !layer) makePetals();
    if (!on && layer) { layer.remove(); layer = null; }
    if (toggle) toggle.textContent = on ? "✿ petals: on" : "✿ petals: off";
    try { localStorage.setItem("bookword-petals", on ? "on" : "off"); } catch (e) { /* storage blocked */ }
  }

  let saved = null;
  try { saved = localStorage.getItem("bookword-petals"); } catch (e) { /* storage blocked */ }
  setPetals(saved ? saved === "on" : !reduceMotion);

  if (toggle) toggle.addEventListener("click", () => setPetals(!layer));
})();
