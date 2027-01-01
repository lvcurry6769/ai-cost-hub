(function () {
  function fmtMoney(v) {
    if (!isFinite(v) || v <= 0) return "$0.00";
    if (v < 0.0001) return "$" + v.toFixed(6);
    if (v < 0.01) return "$" + v.toFixed(4);
    if (v < 10) return "$" + v.toFixed(2);
    return "$" + v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function copyText(text, btn) {
    function done() {
      if (!btn) return;
      const orig = btn.dataset.origLabel || btn.textContent;
      btn.dataset.origLabel = orig;
      btn.textContent = "Copied ✓";
      btn.classList.add("copied");
      setTimeout(() => {
        btn.textContent = orig;
        btn.classList.remove("copied");
      }, 1800);
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done).catch(fallback);
    } else {
      fallback();
    }
    function fallback() {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); done(); } catch (e) {}
      document.body.removeChild(ta);
    }
  }

  // Theme toggle
  const themeBtn = document.getElementById("theme-toggle");
  function syncThemeBtn() {
    if (!themeBtn) return;
    const isLight = document.documentElement.dataset.theme === "light";
    themeBtn.innerHTML = isLight
      ? '<span>☾</span><span class="t-lbl">Dark</span>'
      : '<span>☀</span><span class="t-lbl">Light</span>';
    themeBtn.setAttribute("aria-label", isLight ? "Switch to dark mode" : "Switch to light mode");
  }
  if (themeBtn) {
    syncThemeBtn();
    themeBtn.addEventListener("click", () => {
      const next = document.documentElement.dataset.theme === "light" ? "dark" : "light";
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem("ach_theme", next); } catch (e) {}
      syncThemeBtn();
    });
  }

  // Single-model calculators
  document.querySelectorAll('[data-calc="single"]').forEach((box) => {
    const sel = box.querySelector("[data-model-select]");
    const inEl = box.querySelector("[data-in-tok]");
    const outEl = box.querySelector("[data-out-tok]");
    const reqEl = box.querySelector("[data-req-day]");
    const outReq = box.querySelector("[data-out-req]");
    const outDay = box.querySelector("[data-out-day]");
    const outMonth = box.querySelector("[data-out-month]");
    const outYear = box.querySelector("[data-out-year]");
    const splitInBar = box.querySelector("[data-split-in-bar]");
    const splitOutBar = box.querySelector("[data-split-out-bar]");
    const splitInLbl = box.querySelector("[data-split-in-lbl]");
    const splitOutLbl = box.querySelector("[data-split-out-lbl]");
    const presetBtns = Array.from(box.querySelectorAll("[data-preset]"));
    const quickBtns = Array.from(box.querySelectorAll("[data-pick-slug]"));
    const copyBtn = box.querySelector("[data-copy-calc]");

    let lastSnap = null;

    function syncQuickChips() {
      if (!sel || !quickBtns.length) return;
      quickBtns.forEach((b) => {
        b.classList.toggle("active", b.dataset.pickSlug === sel.value);
      });
    }

    function recalc() {
      let inRate = parseFloat(box.dataset.in || "0");
      let outRate = parseFloat(box.dataset.out || "0");
      let modelLabel = box.dataset.modelName || document.title;
      if (sel && sel.selectedOptions[0]) {
        const opt = sel.selectedOptions[0];
        inRate = parseFloat(opt.dataset.in || "0");
        outRate = parseFloat(opt.dataset.out || "0");
        modelLabel = opt.dataset.label || opt.textContent.split(" (")[0];
      }
      const inTok = Math.max(0, parseFloat(inEl ? inEl.value : "0") || 0);
      const outTok = Math.max(0, parseFloat(outEl ? outEl.value : "0") || 0);
      const reqDay = Math.max(0, parseFloat(reqEl ? reqEl.value : "0") || 0);

      const inReqCost = (inTok / 1e6) * inRate;
      const outReqCost = (outTok / 1e6) * outRate;
      const perReq = inReqCost + outReqCost;
      const day = perReq * reqDay;
      const month = day * 30;
      const year = day * 365;
      const inMonth = inReqCost * reqDay * 30;
      const outMonth = outReqCost * reqDay * 30;

      if (outReq) outReq.textContent = fmtMoney(perReq);
      if (outDay) outDay.textContent = fmtMoney(day);
      if (outMonth) outMonth.textContent = fmtMoney(month);
      if (outYear) outYear.textContent = fmtMoney(year);

      if (splitInBar && splitOutBar && splitInLbl && splitOutLbl) {
        if (month > 0) {
          const inPct = (inMonth / month) * 100;
          const outPct = 100 - inPct;
          splitInBar.style.width = inPct.toFixed(1) + "%";
          splitOutBar.style.width = outPct.toFixed(1) + "%";
          splitInLbl.textContent = `Input: ${fmtMoney(inMonth)}/mo (${inPct.toFixed(0)}%)`;
          splitOutLbl.textContent = `Output: ${fmtMoney(outMonth)}/mo (${outPct.toFixed(0)}%)`;
        } else {
          splitInBar.style.width = "50%";
          splitOutBar.style.width = "50%";
          splitInLbl.textContent = "Input: $0.00/mo";
          splitOutLbl.textContent = "Output: $0.00/mo";
        }
      }

      lastSnap = { modelLabel, inTok, outTok, reqDay, perReq, day, month, year };
      syncQuickChips();
    }

    [sel, inEl, outEl, reqEl].forEach((el) => {
      if (!el) return;
      el.addEventListener("input", () => {
        if (el !== sel) presetBtns.forEach((b) => b.classList.remove("active"));
        recalc();
      });
      el.addEventListener("change", recalc);
    });

    presetBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const parts = (btn.dataset.preset || "").split(",");
        if (parts.length === 3) {
          if (inEl) inEl.value = parts[0];
          if (outEl) outEl.value = parts[1];
          if (reqEl) reqEl.value = parts[2];
          presetBtns.forEach((b) => b.classList.toggle("active", b === btn));
          recalc();
        }
      });
    });

    quickBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        if (!sel) return;
        sel.value = btn.dataset.pickSlug;
        recalc();
      });
    });

    if (copyBtn) {
      copyBtn.addEventListener("click", () => {
        if (!lastSnap) return;
        const lines = [
          `AI Cost Hub Estimate — ${lastSnap.modelLabel}`,
          `Usage: ${lastSnap.inTok.toLocaleString()} in / ${lastSnap.outTok.toLocaleString()} out tokens × ${lastSnap.reqDay.toLocaleString()} req/day`,
          `Per Request: ${fmtMoney(lastSnap.perReq)} | Daily: ${fmtMoney(lastSnap.day)} | Monthly: ${fmtMoney(lastSnap.month)} | Yearly: ${fmtMoney(lastSnap.year)}`,
          location.href,
        ];
        copyText(lines.join("\n"), copyBtn);
      });
    }

    recalc();
  });

  // Side-by-side comparison calculators
  document.querySelectorAll('[data-calc="compare"]').forEach((box) => {
    const aIn = parseFloat(box.dataset.aIn || "0");
    const aOut = parseFloat(box.dataset.aOut || "0");
    const aName = box.dataset.aName || "Model A";
    const bIn = parseFloat(box.dataset.bIn || "0");
    const bOut = parseFloat(box.dataset.bOut || "0");
    const bName = box.dataset.bName || "Model B";

    const inEl = box.querySelector("[data-in-tok]");
    const outEl = box.querySelector("[data-out-tok]");
    const reqEl = box.querySelector("[data-req-day]");
    const aMonthEl = box.querySelector("[data-a-month]");
    const bMonthEl = box.querySelector("[data-b-month]");
    const verdictEl = box.querySelector("[data-verdict]");
    const aBar = box.querySelector("[data-a-bar]");
    const bBar = box.querySelector("[data-b-bar]");
    const aBarVal = box.querySelector("[data-a-bar-val]");
    const bBarVal = box.querySelector("[data-b-bar-val]");
    const presetBtns = Array.from(box.querySelectorAll("[data-preset]"));
    const copyBtn = box.querySelector("[data-copy-compare]");

    let lastCmp = null;

    function recalc() {
      const inTok = Math.max(0, parseFloat(inEl ? inEl.value : "0") || 0);
      const outTok = Math.max(0, parseFloat(outEl ? outEl.value : "0") || 0);
      const reqDay = Math.max(0, parseFloat(reqEl ? reqEl.value : "0") || 0);

      const aMonth = ((inTok / 1e6) * aIn + (outTok / 1e6) * aOut) * reqDay * 30;
      const bMonth = ((inTok / 1e6) * bIn + (outTok / 1e6) * bOut) * reqDay * 30;

      if (aMonthEl) aMonthEl.textContent = fmtMoney(aMonth);
      if (bMonthEl) bMonthEl.textContent = fmtMoney(bMonth);

      let verdict = "Same cost";
      if (Math.abs(aMonth - bMonth) >= 0.0001) {
        if (aMonth < bMonth) {
          const save = bMonth - aMonth;
          const pct = bMonth > 0 ? (save / bMonth) * 100 : 0;
          verdict = `${aName} saves ${fmtMoney(save)}/mo (${pct.toFixed(0)}%)`;
        } else {
          const save = aMonth - bMonth;
          const pct = aMonth > 0 ? (save / aMonth) * 100 : 0;
          verdict = `${bName} saves ${fmtMoney(save)}/mo (${pct.toFixed(0)}%)`;
        }
      }
      if (verdictEl) verdictEl.textContent = verdict;

      const maxM = Math.max(aMonth, bMonth);
      if (aBar) aBar.style.width = (maxM > 0 ? Math.max(4, (aMonth / maxM) * 100) : 0).toFixed(1) + "%";
      if (bBar) bBar.style.width = (maxM > 0 ? Math.max(4, (bMonth / maxM) * 100) : 0).toFixed(1) + "%";
      if (aBarVal) aBarVal.textContent = fmtMoney(aMonth) + "/mo";
      if (bBarVal) bBarVal.textContent = fmtMoney(bMonth) + "/mo";

      lastCmp = { inTok, outTok, reqDay, aMonth, bMonth, verdict };
    }

    [inEl, outEl, reqEl].forEach((el) => {
      if (!el) return;
      el.addEventListener("input", () => {
        presetBtns.forEach((b) => b.classList.remove("active"));
        recalc();
      });
    });

    presetBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const parts = (btn.dataset.preset || "").split(",");
        if (parts.length === 3) {
          if (inEl) inEl.value = parts[0];
          if (outEl) outEl.value = parts[1];
          if (reqEl) reqEl.value = parts[2];
          presetBtns.forEach((b) => b.classList.toggle("active", b === btn));
          recalc();
        }
      });
    });

    if (copyBtn) {
      copyBtn.addEventListener("click", () => {
        if (!lastCmp) return;
        const lines = [
          `AI Cost Hub Comparison: ${aName} vs ${bName}`,
          `Usage: ${lastCmp.inTok.toLocaleString()} in / ${lastCmp.outTok.toLocaleString()} out tokens × ${lastCmp.reqDay.toLocaleString()} req/day`,
          `${aName}: ${fmtMoney(lastCmp.aMonth)}/mo | ${bName}: ${fmtMoney(lastCmp.bMonth)}/mo`,
          `Winner: ${lastCmp.verdict}`,
          location.href,
        ];
        copyText(lines.join("\n"), copyBtn);
      });
    }

    recalc();
  });

  // Pricing table search, quick filters, column sorting & expand toggle
  const table = document.getElementById("models-table");
  if (table) {
    const tbody = table.querySelector("tbody");
    const rows = Array.from(tbody.querySelectorAll("tr[data-rank]"));
    const searchEl = document.getElementById("filter-search");
    const provEl = document.getElementById("filter-provider");
    const sortEl = document.getElementById("filter-sort");
    const countEl = document.getElementById("visible-count");
    const emptyRow = document.getElementById("empty-row");
    const qfBtns = Array.from(document.querySelectorAll("[data-qf]"));
    const sortHeaders = Array.from(table.querySelectorAll("th[data-sort-col]"));
    const tableWrap = document.getElementById("table-wrap");
    const expandBtn = document.getElementById("toggle-table-height");

    function updateHeaderArrows(mode) {
      sortHeaders.forEach((th) => {
        const col = th.dataset.sortCol;
        const ind = th.querySelector(".sort-ind");
        th.classList.remove("sorted");
        if (mode === col + "_asc") {
          th.classList.add("sorted");
          if (ind) ind.textContent = "↑";
        } else if (mode === col + "_desc") {
          th.classList.add("sorted");
          if (ind) ind.textContent = "↓";
        } else if (ind) {
          ind.textContent = "↕";
        }
      });
    }

    function applyTable() {
      const q = (searchEl ? searchEl.value : "").trim().toLowerCase();
      const prov = provEl ? provEl.value : "";
      const sortMode = sortEl ? sortEl.value : "default";

      qfBtns.forEach((b) => b.classList.toggle("active", b.dataset.qf === prov));
      updateHeaderArrows(sortMode);

      const sorted = rows.slice().sort((a, b) => {
        if (sortMode === "in_asc") return parseFloat(a.dataset.in) - parseFloat(b.dataset.in);
        if (sortMode === "in_desc") return parseFloat(b.dataset.in) - parseFloat(a.dataset.in);
        if (sortMode === "out_asc") return parseFloat(a.dataset.out) - parseFloat(b.dataset.out);
        if (sortMode === "out_desc") return parseFloat(b.dataset.out) - parseFloat(a.dataset.out);
        if (sortMode === "ctx_desc") return parseFloat(b.dataset.ctx) - parseFloat(a.dataset.ctx);
        if (sortMode === "ctx_asc") return parseFloat(a.dataset.ctx) - parseFloat(b.dataset.ctx);
        return parseInt(a.dataset.rank, 10) - parseInt(b.dataset.rank, 10);
      });

      const frag = document.createDocumentFragment();
      let visible = 0;
      sorted.forEach((tr) => {
        const matchQ = !q || (tr.dataset.search || "").includes(q);
        const matchP =
          !prov ||
          (prov === "__free__" ? tr.dataset.free === "1" : tr.dataset.provider === prov);
        const show = matchQ && matchP;
        tr.hidden = !show;
        if (show) visible++;
        frag.appendChild(tr);
      });
      if (emptyRow) {
        emptyRow.hidden = visible > 0;
        frag.appendChild(emptyRow);
      }
      tbody.appendChild(frag);
      if (countEl) countEl.textContent = String(visible);
    }

    if (searchEl) searchEl.addEventListener("input", applyTable);
    if (provEl) provEl.addEventListener("change", applyTable);
    if (sortEl) sortEl.addEventListener("change", applyTable);

    qfBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        if (provEl) provEl.value = btn.dataset.qf;
        applyTable();
      });
    });

    sortHeaders.forEach((th) => {
      th.addEventListener("click", () => {
        if (!sortEl) return;
        const col = th.dataset.sortCol;
        const cur = sortEl.value;
        if (col === "ctx") {
          sortEl.value = cur === "ctx_desc" ? "ctx_asc" : "ctx_desc";
        } else {
          sortEl.value = cur === col + "_asc" ? col + "_desc" : col + "_asc";
        }
        applyTable();
      });
    });

    if (expandBtn && tableWrap) {
      expandBtn.addEventListener("click", () => {
        const collapsed = tableWrap.classList.toggle("collapsed");
        expandBtn.textContent = collapsed
          ? `Expand all ${rows.length} models ↓`
          : "Collapse table view ↑";
      });
    }

    applyTable();
  }
})();