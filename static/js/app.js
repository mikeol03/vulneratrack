/* VulneraTrack — JS sin dependencias externas (funciona sin internet). */
(function () {
  const COLORES = { Critica: "#e5484d", Alta: "#f5a524", Media: "#f2cc3d", Baja: "#3ccf91" };
  const ETQ = { Critica: "Crítica", "En Analisis": "En Análisis", "En Remediacion": "En Remediación" };
  const COLOR_ESTADO = {
    Abierta: "#3fa7ff", "En Analisis": "#a58cff", "En Remediacion": "#6c4cf5",
    Mitigada: "#f2cc3d", Verificada: "#3ccf91", "Riesgo Aceptado": "#888",
  };
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  function donut(dist) {
    const svg = document.getElementById("donut");
    const ley = document.getElementById("leyenda");
    if (!svg) return;
    const total = Object.values(dist).reduce((a, b) => a + b, 0);
    let off = 25, html = '<circle cx="21" cy="21" r="15.915" fill="none" stroke="#24264a" stroke-width="7"/>', lhtml = "";
    for (const k of ["Critica", "Alta", "Media", "Baja"]) {
      const n = dist[k] || 0;
      const pct = total ? (n * 100) / total : 0;
      if (pct > 0) {
        html += `<circle cx="21" cy="21" r="15.915" fill="none" stroke="${COLORES[k]}" stroke-width="7" stroke-dasharray="${pct} ${100 - pct}" stroke-dashoffset="${off}"/>`;
        off = (off - pct + 100) % 100;
      }
      lhtml += `<li><i style="background:${COLORES[k]}"></i>${ETQ[k] || k} <b style="margin-left:auto;padding-left:12px">${Math.round(pct)}%</b> <span class="sub">(${n})</span></li>`;
    }
    html += `<text x="21" y="22.5" text-anchor="middle" fill="#e8e8f5" font-size="6" font-weight="700">${total}</text>`;
    svg.innerHTML = html;
    ley.innerHTML = lhtml;
  }

  function barras(top) {
    const cont = document.getElementById("barras");
    const etq = document.getElementById("etq-barras");
    if (!cont) return;
    if (!top.length) { cont.innerHTML = '<p class="sub" style="margin:auto">Sin tickets abiertos</p>'; etq.innerHTML = ""; return; }
    const max = Math.max(...top.map((t) => t.total));
    cont.innerHTML = top.map((t) => `<div class="barra"><div class="b" style="height:${(t.total / max) * 88}%"><span>${t.total}</span></div></div>`).join("");
    etq.innerHTML = top.map((t) => `<div>${esc(t.host)}</div>`).join("");
  }

  function estados(pe) {
    const bar = document.getElementById("estado-bar");
    const ley = document.getElementById("estado-leyenda");
    if (!bar) return;
    const total = Object.values(pe).reduce((a, b) => a + b, 0) || 1;
    bar.innerHTML = Object.entries(pe).map(([e, n]) => `<div title="${e}: ${n}" style="width:${(n * 100) / total}%;background:${COLOR_ESTADO[e]}"></div>`).join("");
    ley.innerHTML = Object.entries(pe).map(([e, n]) => `<span><i style="display:inline-block;width:10px;height:10px;border-radius:2px;background:${COLOR_ESTADO[e]}"></i> ${ETQ[e] || e}: <b>${n}</b></span>`).join("");
  }

  function pintar(m) {
    const set = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
    set("m-abiertas", m.abiertas); set("m-abiertas2", m.abiertas); set("m-criticas", m.criticas);
    set("m-mttr", m.mttr_horas); set("m-activos", m.activos); set("m-cerradas", m.cerradas);
    set("m-vencidos", m.vencidos); set("m-actualizado", m.actualizado);
    donut(m.distribucion); barras(m.top_activos); estados(m.por_estado);
  }

  window.VT = {
    dashboard(url) {
      pintar(window.VT_METRICAS);
      setInterval(() => fetch(url, { credentials: "same-origin" }).then((r) => r.ok && r.json()).then((m) => m && pintar(m)).catch(() => {}), 30000);
    },
  };

  // Pestañas (Ingesta de Hallazgos)
  document.querySelectorAll("[data-tab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-tab]").forEach((b) => b.classList.toggle("activo", b === btn));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("activo", p.id === btn.dataset.tab));
    });
  });

  // Zona de arrastrar y soltar
  const dz = document.getElementById("dropzone");
  if (dz) {
    const input = document.getElementById("archivo");
    const nombre = document.getElementById("nombre-archivo");
    const mostrar = () => { nombre.textContent = input.files.length ? "📄 " + input.files[0].name : ""; };
    dz.addEventListener("click", () => input.click());
    dz.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); input.click(); } });
    input.addEventListener("change", mostrar);
    ["dragenter", "dragover"].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.add("sobre"); }));
    ["dragleave", "drop"].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.remove("sobre"); }));
    dz.addEventListener("drop", (e) => { if (e.dataTransfer.files.length) { input.files = e.dataTransfer.files; mostrar(); } });
  }

  // Vista previa de severidad CVSS en registro manual
  const cvss = document.getElementById("puntaje_cvss");
  if (cvss) {
    const out = document.getElementById("sev-preview");
    const calc = () => {
      const v = parseFloat(cvss.value);
      let s = "—", c = "";
      if (isNaN(v)) s = "—";
      else if (v < 0 || v > 10) { s = "Fuera de rango (0.0 – 10.0)"; c = "b-critica"; }
      else if (v === 0) { s = "Ninguna"; c = "b-ninguna"; }
      else if (v <= 3.9) { s = "Baja"; c = "b-baja"; }
      else if (v <= 6.9) { s = "Media"; c = "b-media"; }
      else if (v <= 8.9) { s = "Alta"; c = "b-alta"; }
      else { s = "Crítica"; c = "b-critica"; }
      out.className = "badge " + c; out.textContent = s;
    };
    cvss.addEventListener("input", calc); calc();
  }

  // Confirmaciones sin usar alert() nativo bloqueante: se usa confirm solo en formularios marcados
  document.querySelectorAll("form[data-confirmar]").forEach((f) => {
    f.addEventListener("submit", (e) => { if (!window.confirm(f.dataset.confirmar)) e.preventDefault(); });
  });
})();
