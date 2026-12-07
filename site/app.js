/* ============================================================
   CASA BASE — interações do guia
   ============================================================ */
(function () {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
  const STORAGE = "casabase.progress.v1";
  const PHASE_KEY = "casabase.phase.v1";

  const brl = (v) => new Intl.NumberFormat("pt-BR", {
    style: "currency", currency: "BRL", maximumFractionDigits: 0,
  }).format(v);
  const num = (v) => new Intl.NumberFormat("pt-BR").format(v);

  const storage = {
    get(key, fallback) {
      try {
        const raw = localStorage.getItem(key);
        return raw ? JSON.parse(raw) : fallback;
      } catch (e) { return fallback; }
    },
    set(key, value) {
      try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* ignore */ }
    },
    remove(key) {
      try { localStorage.removeItem(key); } catch (e) { /* ignore */ }
    },
  };

  let toastTimer;
  function toast(message) {
    const el = $("#toast");
    if (!el) return;
    el.textContent = message;
    el.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("is-visible"), 2600);
  }

  async function copyText(text, okMessage) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      }
      toast(okMessage || "Copiado.");
    } catch (e) {
      toast("Não foi possível copiar. Selecione manualmente.");
    }
  }

  /* ---------------- menu ---------------- */
  function initMenu() {
    const toggle = $(".menu-toggle");
    const nav = $("#menu-mobile");
    if (!toggle || !nav) return;
    toggle.addEventListener("click", () => {
      const open = nav.hasAttribute("hidden");
      nav.toggleAttribute("hidden", !open);
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
    });
    $$("a", nav).forEach((a) => a.addEventListener("click", () => {
      nav.setAttribute("hidden", "");
      toggle.setAttribute("aria-expanded", "false");
    }));
  }

  /* ---------------- reveal ---------------- */
  function initReveal() {
    const items = $$(".reveal");
    if (!("IntersectionObserver" in window) || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      items.forEach((el) => el.classList.add("is-visible"));
      return;
    }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    items.forEach((el) => io.observe(el));
  }

  /* ---------------- projeto / planta ---------------- */
  function initPlan() {
    const tabs = $$(".plan-tab");
    const image = $("#plan-image");
    const title = $("#plan-title");
    const desc = $("#plan-desc");
    const download = $(".plan-actions a[download]");
    const stage = $("#plan-stage");
    if (!tabs.length || !image) return;

    tabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        tabs.forEach((t) => {
          t.classList.toggle("is-active", t === tab);
          t.setAttribute("aria-selected", String(t === tab));
        });
        image.src = tab.dataset.src;
        image.alt = tab.dataset.title;
        title.textContent = tab.dataset.title;
        desc.textContent = tab.dataset.desc;
        if (download) download.href = tab.dataset.src;
        if (stage) stage.scrollTop = 0;
      });
    });

    const dialog = $("#plan-dialog");
    const dialogImg = $("#plan-dialog-img");
    const dialogTitle = $("#plan-dialog-title");
    const open = () => {
      if (!dialog || !dialog.showModal) return;
      dialogImg.src = image.src;
      dialogImg.alt = image.alt;
      dialogTitle.textContent = title.textContent;
      const link = $("#plan-dialog-link");
      if (link) link.href = image.src;
      dialog.showModal();
    };
    $("#plan-expand")?.addEventListener("click", open);
    image.addEventListener("click", open);
    image.style.cursor = "zoom-in";

    $$(".modal-close", dialog).forEach((btn) => btn.addEventListener("click", () => dialog.close()));
    dialog?.addEventListener("click", (e) => { if (e.target === dialog) dialog.close(); });
  }

  function initRooms() {
    const list = $("#room-list");
    const dialog = $("#room-dialog");
    if (!list || !dialog) return;
    const icons = {
      sofa: "◒", pan: "◍", wash: "▤", bed: "▭", drop: "◉", arrow: "→", sun: "☼", car: "▰", tree: "♧",
    };
    list.innerHTML = ROOMS.map((r, i) => `
      <button class="room-card" type="button" data-room="${r.id}">
        <span class="r-index">${String(i + 1).padStart(2, "0")}</span>
        <span class="r-name">${r.nome}<span class="r-dims">${r.dims}</span></span>
        <span class="r-area">${r.area}</span>
      </button>`).join("");

    list.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-room]");
      if (!btn) return;
      const room = ROOMS.find((r) => r.id === btn.dataset.room);
      if (!room) return;
      $("#room-dialog-tag").textContent = room.icon ? icons[room.icon] + "  ambiente" : "ambiente";
      $("#room-dialog-title").textContent = room.nome;
      $("#room-dialog-meta").textContent = `${room.area}  ·  ${room.dims}`;
      $("#room-dialog-note").textContent = room.nota;
      dialog.showModal();
    });
    $$(".modal-close", dialog).forEach((btn) => btn.addEventListener("click", () => dialog.close()));
    dialog.addEventListener("click", (e) => { if (e.target === dialog) dialog.close(); });
  }

  /* ---------------- roteiro ---------------- */
  let progress = storage.get(STORAGE, {});
  let activePhase = Math.min(
    Number(storage.get(PHASE_KEY, 0)) || 0,
    PHASES.length - 1
  );

  const allTasks = PHASES.flatMap((p) => p.tasks.map((t) => t[0]));
  const isDone = (id) => !!progress[id];
  const phaseDone = (phase) => phase.tasks.every(([id]) => isDone(id));
  const phaseCount = (phase) => phase.tasks.filter(([id]) => isDone(id)).length;

  function saveProgress() {
    storage.set(STORAGE, progress);
    storage.set(PHASE_KEY, activePhase);
  }

  function updateProgressUI() {
    const done = allTasks.filter(isDone).length;
    const pct = Math.round((done / allTasks.length) * 100);
    $("#progress-pct").textContent = pct + "%";
    $("#progress-bar").style.width = pct + "%";
    const track = $("#progress-track");
    if (track) track.setAttribute("aria-valuenow", String(pct));
    $("#progress-note").textContent = `${done} de ${allTasks.length} passos concluídos · ${activePhaseLabel()}`;

    $$(".phase-btn").forEach((btn) => {
      const phase = PHASES.find((p) => p.id === btn.dataset.phase);
      if (!phase) return;
      const n = phaseCount(phase);
      const mini = $(".p-mini span", btn);
      if (mini) mini.style.width = `${Math.round((n / phase.tasks.length) * 100)}%`;
      btn.classList.toggle("is-done", n === phase.tasks.length);
    });

    const next = findNextTask();
    const strong = $("#next-step strong");
    const note = $("#next-step .mono-label");
    if (next) {
      if (strong) strong.textContent = next.task;
      if (note) note.textContent = `Fase ${next.phase.n} — ${next.phase.title}`;
    } else {
      if (strong) strong.textContent = "Tudo concluído. Boa mudança!";
      if (note) note.textContent = "Fim do roteiro";
    }
  }

  function activePhaseLabel() {
    const phase = PHASES[activePhase];
    return phase ? `fase ${phase.n} — ${phase.title}` : "";
  }

  function findNextTask() {
    for (const phase of PHASES) {
      for (const [id, task] of phase.tasks) {
        if (!isDone(id)) return { phase, id, task };
      }
    }
    return null;
  }

  function renderRail() {
    const rail = $("#phase-rail");
    if (!rail) return;
    rail.innerHTML = PHASES.map((phase, i) => {
      const pct = Math.round((phaseCount(phase) / phase.tasks.length) * 100);
      return `<button class="phase-btn${i === activePhase ? " is-active" : ""}${phaseDone(phase) ? " is-done" : ""}" type="button" role="tab" aria-selected="${i === activePhase}" data-phase="${phase.id}">
        <span class="p-num">${phase.n}</span>
        <span class="p-title">${phase.title}</span>
        <span class="p-mini"><span style="width:${pct}%"></span></span>
      </button>`;
    }).join("");
    rail.querySelectorAll(".phase-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = PHASES.findIndex((p) => p.id === btn.dataset.phase);
        if (idx < 0) return;
        activePhase = idx;
        saveProgress();
        renderRail();
        renderPhase();
        updateProgressUI();
      });
    });
  }

  function renderPhase() {
    const panel = $("#phase-panel");
    const phase = PHASES[activePhase];
    if (!panel || !phase) return;
    const n = phaseCount(phase);
    const total = phase.tasks.length;
    panel.innerHTML = `
      <div class="phase-panel-head">
        <div>
          <span class="mono-label">Fase ${phase.n}</span>
          <h3>${phase.title}</h3>
          <p>${phase.sub}</p>
        </div>
        <span class="phase-count">${n}/${total} concluídos</span>
      </div>
      <div class="task-list">
        ${phase.tasks.map(([id, label]) => `
          <label class="task">
            <input type="checkbox" data-task="${id}" ${isDone(id) ? "checked" : ""}>
            <span>${label}</span>
          </label>`).join("")}
      </div>
      <div class="phase-actions">
        <button class="btn btn-ghost btn-small" type="button" id="phase-complete">Marcar fase como concluída</button>
        <span class="phase-hint">O progresso é salvo neste navegador.</span>
      </div>`;
    panel.querySelectorAll("input[data-task]").forEach((input) => {
      input.addEventListener("change", () => {
        progress[input.dataset.task] = input.checked;
        saveProgress();
        updateProgressUI();
        const count = $(".phase-count", panel);
        if (count) count.textContent = `${phaseCount(phase)}/${total} concluídos`;
      });
    });
    $("#phase-complete")?.addEventListener("click", () => {
      phase.tasks.forEach(([id]) => { progress[id] = true; });
      saveProgress();
      renderRail();
      renderPhase();
      updateProgressUI();
      toast("Fase concluída. Próximo passo liberado.");
    });
  }

  function initRoadmap() {
    if (!$("#phase-rail")) return;
    renderRail();
    renderPhase();
    updateProgressUI();

    $("#next-step-btn")?.addEventListener("click", () => {
      const next = findNextTask();
      if (!next) { toast("Tudo concluído. Parabéns!"); return; }
      const idx = PHASES.findIndex((p) => p.id === next.phase.id);
      if (idx >= 0) activePhase = idx;
      saveProgress();
      renderRail();
      renderPhase();
      updateProgressUI();
      $("#phase-panel")?.scrollIntoView({ behavior: "smooth", block: "start" });
    });

    $("#reset-progress")?.addEventListener("click", () => {
      if (!window.confirm("Reiniciar todo o progresso do roteiro?")) return;
      progress = {};
      activePhase = 0;
      storage.remove(STORAGE);
      storage.remove(PHASE_KEY);
      renderRail();
      renderPhase();
      updateProgressUI();
      toast("Roteiro reiniciado.");
    });
  }

  /* ---------------- orçamento ---------------- */
  function initBudget() {
    const form = $("#budget-form");
    if (!form) return;
    const standard = $("#standard");
    const region = $("#region");
    const diy = $("#diy");
    const cont = $("#contingency");
    const regionOut = $("#region-out");
    const diyOut = $("#diy-out");
    const contOut = $("#cont-out");

    const presets = {
      economico: { standard: "1", region: 100, diy: 0, cont: 10 },
      conforto: { standard: "1.25", region: 100, diy: 0, cont: 10 },
      premium: { standard: "1.55", region: 100, diy: 0, cont: 10 },
    };

    const bars = $("#budget-bars");
    bars.innerHTML = ORCAMENTO.etapas.map((e) => `
      <div class="bar-row">
        <span>${e.nome}</span>
        <span class="bar-track"><span class="bar-fill" data-bar="${e.nome}"></span></span>
        <span class="bar-val" data-val="${e.nome}"></span>
      </div>`).join("");

    function calc() {
      const s = Number(standard.value) || 1;
      const r = (Number(region.value) || 100) / 100;
      const d = (Number(diy.value) || 0) / 100;
      const c = (Number(cont.value) || 10) / 100;
      const direct = ORCAMENTO.totalDireto * s * r * (1 - d);
      const contingency = direct * c;
      const total = direct + contingency;
      const totalM2 = total / CASA.area;

      regionOut.textContent = Math.round(r * 100) + "%";
      diyOut.textContent = Math.round(d * 100) + "%";
      contOut.textContent = Math.round(c * 100) + "%";
      $("#budget-total").textContent = brl(total);
      $("#budget-m2").textContent = brl(totalM2);
      $("#budget-direct").textContent = brl(direct);
      $("#budget-cont").textContent = brl(contingency);

      const values = ORCAMENTO.etapas.map((e) => e.valor * s * r * (1 - d) * (1 + c));
      const max = Math.max(...values);
      ORCAMENTO.etapas.forEach((e, i) => {
        const fill = $(`[data-bar="${e.nome}"]`);
        const val = $(`[data-val="${e.nome}"]`);
        if (fill) fill.style.width = `${Math.round((values[i] / max) * 100)}%`;
        if (val) val.textContent = brl(values[i]);
      });
      return { s, r, d, c, direct, contingency, total, totalM2 };
    }

    [standard, region, diy, cont].forEach((el) => el.addEventListener("input", () => {
      $$(".preset").forEach((p) => p.classList.remove("is-active"));
      calc();
    }));
    standard.addEventListener("change", calc);
    form.addEventListener("submit", (e) => e.preventDefault());

    $$(".preset").forEach((btn) => {
      btn.addEventListener("click", () => {
        const p = presets[btn.dataset.preset];
        if (!p) return;
        standard.value = p.standard;
        region.value = p.region;
        diy.value = p.diy;
        cont.value = p.cont;
        $$(".preset").forEach((b) => b.classList.toggle("is-active", b === btn));
        calc();
      });
    });

    $("#copy-budget")?.addEventListener("click", () => {
      const v = calc();
      const text = [
        "CASA BASE — simulação de orçamento",
        `Padrão: ${standard.options[standard.selectedIndex].text}`,
        `Fator regional: ${Math.round(v.r * 100)}%`,
        `Economia com mutirão: ${Math.round(v.d * 100)}%`,
        `Contingência: ${Math.round(v.c * 100)}%`,
        `Total direto: ${brl(v.direct)}`,
        `Contingência: ${brl(v.contingency)}`,
        `TOTAL: ${brl(v.total)}`,
        `Custo por m² da casa: ${brl(v.totalM2)}`,
        "Base: dez/2026, Sudeste. Não inclui terreno, projeto, móveis e equipamentos de AC.",
      ].join("\n");
      copyText(text, "Resumo do orçamento copiado.");
    });

    calc();
  }

  /* ---------------- materiais ---------------- */
  function initMaterials() {
    const form = $("#materials-form");
    if (!form) return;
    const wall = $("#wall-area");
    const roof = $("#roof-area");
    const floor = $("#floor-area");
    const wet = $("#wet-area");

    const list = $("#material-list");
    function calc() {
      const w = Number(wall.value);
      const r = Number(roof.value);
      const a = Number(floor.value);
      const m = Number(wet.value);
      $("#wall-out").textContent = `${num(w)} m²`;
      $("#roof-out").textContent = `${num(r)} m²`;
      $("#floor-out").textContent = `${num(a)} m²`;
      $("#wet-out").textContent = `${num(m)} m²`;

      list.innerHTML = Object.entries(MATERIAL_FORMULAS).map(([key, item]) => {
        const value = item.calc(w, a, r, m);
        return `<div class="material-card">
          <span class="m-label">${item.label}</span>
          <div class="m-value"><strong>${num(value)}</strong><em>${item.un}</em></div>
          <small>${item.help}</small>
        </div>`;
      }).join("");
      return { w, r, a, m };
    }
    [wall, roof, floor, wet].forEach((el) => el.addEventListener("input", calc));
    form.addEventListener("submit", (e) => e.preventDefault());

    $("#copy-materials")?.addEventListener("click", () => {
      const { w, r, a, m } = calc();
      const lines = [
        "CASA BASE — lista estimada de materiais",
        `Parede: ${w} m²`,
        `Telhado: ${r} m²`,
        `Piso: ${a} m²`,
        `Área molhada: ${m} m²`,
        "",
        ...Object.entries(MATERIAL_FORMULAS).map(([key, item]) => {
          const value = item.calc(w, a, r, m);
          return `${item.label}: ${num(value)} ${item.un} — ${item.help}`;
        }),
        "",
        "Estimativa de anteprojeto. Confirme com o projeto executivo e o fornecedor.",
      ];
      copyText(lines.join("\n"), "Lista de materiais copiada.");
    });

    calc();
  }

  /* ---------------- decisões ---------------- */
  function initDecisions() {
    const grid = $("#decision-grid");
    if (!grid) return;
    grid.innerHTML = DECISIONS.map((d) => `
      <article class="decision-card reveal">
        <span class="decision-tag">${d.tag}</span>
        <h3>${d.title}</h3>
        <p class="decision-verdict">${d.verdict}</p>
        <div class="decision-body">
          <div><h4>A favor</h4><ul>${d.pros.map((p) => `<li>${p}</li>`).join("")}</ul></div>
          <div class="cons"><h4>Atenção</h4><ul>${d.cons.map((p) => `<li>${p}</li>`).join("")}</ul></div>
        </div>
        <p class="decision-when"><strong>Quando não vale:</strong> ${d.when}</p>
      </article>`).join("");
    // re-observa os cards criados
    initReveal();
  }

  /* ---------------- capítulos ---------------- */
  function initChapters() {
    const grid = $("#chapter-grid");
    const search = $("#manual-search");
    if (!grid) return;
    grid.innerHTML = CHAPTERS.map((c) => `
      <a class="chapter-card" href="manual/${c.slug}.html" data-search="${(c.title + " " + c.sub).toLowerCase()}">
        <span class="c-num">${c.n}</span>
        <h3>${c.title}</h3>
        <p>${c.sub}</p>
        <span class="c-arrow">Ler capítulo →</span>
      </a>`).join("");

    if (!search) return;
    search.addEventListener("input", () => {
      const q = search.value.trim().toLowerCase();
      let visible = 0;
      $$(".chapter-card", grid).forEach((card) => {
        const show = !q || (card.dataset.search || "").includes(q);
        card.style.display = show ? "" : "none";
        if (show) visible++;
      });
      let empty = $(".no-results", grid.parentElement);
      if (!visible && !empty) {
        empty = document.createElement("p");
        empty.className = "no-results";
        empty.textContent = "Nenhum capítulo encontrado. Tente outra palavra.";
        grid.insertAdjacentElement("afterend", empty);
      } else if (visible && empty) {
        empty.remove();
      }
    });
  }

  /* ---------------- inicialização ---------------- */
  function init() {
    initMenu();
    initReveal();
    initPlan();
    initRooms();
    initRoadmap();
    initBudget();
    initMaterials();
    initDecisions();
    initChapters();
    const y = $("#year");
    if (y) y.textContent = new Date().getFullYear();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
