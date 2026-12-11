(() => {
  const $ = id => document.getElementById(id);
  const f = $("f"), svc = $("svc"), bar = $("bar"), dEl = $("date"), slotsEl = $("slots"), err = $("err");
  let chosen = null;
  const text = sel => sel.options[sel.selectedIndex].text;
  function sum() {
    const o = svc.options[svc.selectedIndex];
    const d = dEl.value ? new Date(dEl.value + "T12:00:00").toLocaleDateString("en-US", {weekday: "long", month: "long", day: "numeric"}) : "";
    $("sum").textContent = "";
    const b = document.createElement("b"); b.textContent = text(svc);
    $("sum").append(b, ` · ${o.dataset.duration} min`, document.createElement("br"),
      [text(bar), d, chosen ? chosen.label : ""].filter(Boolean).join(" · "));
  }
  async function load() {
    chosen = null; sum(); slotsEl.innerHTML = '<span class="hint">Loading times…</span>';
    if (!dEl.value) return;
    try {
      const r = await fetch(f.dataset.slots + "?" + new URLSearchParams({service: svc.value, barber: bar.value, date: dEl.value}));
      const j = await r.json(); slotsEl.innerHTML = "";
      if (!j.slots.length) { const s = document.createElement("span"); s.className = "hint"; s.textContent = j.message || "No times available."; slotsEl.append(s); return; }
      j.slots.forEach(t => {
        const b = document.createElement("button"); b.type = "button"; b.className = "slot"; b.textContent = t.label; b.setAttribute("aria-pressed", "false");
        b.onclick = () => { chosen = t; slotsEl.querySelectorAll(".slot").forEach(x => x.setAttribute("aria-pressed", "false")); b.setAttribute("aria-pressed", "true"); sum(); };
        slotsEl.append(b);
      });
    } catch { slotsEl.innerHTML = '<span class="hint">Could not load times. Please try again.</span>'; }
  }
  [svc, bar, dEl].forEach(e => e.addEventListener("change", load));
  document.querySelectorAll("[data-pick]").forEach(a => a.addEventListener("click", () => { bar.value = a.dataset.pick; load(); }));
  f.addEventListener("submit", async e => {
    e.preventDefault(); err.textContent = "";
    if (!chosen) { err.textContent = "Please choose a time."; return; }
    const btn = f.querySelector("button[type=submit]"); btn.disabled = true;
    try {
      const r = await fetch(f.dataset.book, {method: "POST", headers: {"Content-Type": "application/json", "X-CSRFToken": f.querySelector("[name=csrfmiddlewaretoken]").value},
        body: JSON.stringify({service: svc.value, barber: bar.value, date: dEl.value, time: chosen.value, name: $("name").value.trim(), phone: $("phone").value.trim(), email: $("email").value.trim()})});
      const j = await r.json();
      if (!r.ok) { err.textContent = j.errors.join(" "); if (r.status === 409) load(); btn.disabled = false; return; }
      $("doneTxt").textContent = j.message; f.style.display = "none"; $("done").style.display = "block";
    } catch { err.textContent = "Network error. Please try again."; btn.disabled = false; }
  });
  load();
})();
