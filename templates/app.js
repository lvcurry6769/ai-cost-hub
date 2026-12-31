(function () {
  function fmtUSD(val) {
    if (!isFinite(val) || val === 0) return "$0.00";
    if (val < 0.0001) return "$" + val.toFixed(6);
    if (val < 0.01) return "$" + val.toFixed(4);
    if (val < 100) return "$" + val.toFixed(2);
    return "$" + val.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function calcCost(inRate, outRate, inTok, outTok, reqPerDay) {
    var perReq = (inTok / 1e6) * inRate + (outTok / 1e6) * outRate;
    var daily = perReq * reqPerDay;
    return { perReq: perReq, daily: daily, monthly: daily * 30, yearly: daily * 365 };
  }

  function bindPresets(container, onUpdate) {
    var btns = container.querySelectorAll("[data-preset]");
    btns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var parts = btn.getAttribute("data-preset").split(",");
        var inEl = container.querySelector("[data-in-tok]");
        var outEl = container.querySelector("[data-out-tok]");
        var reqEl = container.querySelector("[data-req-day]");
        if (inEl) inEl.value = parts[0];
        if (outEl) outEl.value = parts[1];
        if (reqEl) reqEl.value = parts[2];
        onUpdate();
      });
    });
  }

  // 1) Single-model or Home interactive calculator
  document.querySelectorAll("[data-calc='single']").forEach(function (box) {
    var selectEl = box.querySelector("[data-model-select]");
    var inEl = box.querySelector("[data-in-tok]");
    var outEl = box.querySelector("[data-out-tok]");
    var reqEl = box.querySelector("[data-req-day]");

    function getRates() {
      if (selectEl) {
        var opt = selectEl.options[selectEl.selectedIndex];
        return {
          inRate: parseFloat(opt.getAttribute("data-in")) || 0,
          outRate: parseFloat(opt.getAttribute("data-out")) || 0
        };
      }
      return {
        inRate: parseFloat(box.getAttribute("data-in")) || 0,
        outRate: parseFloat(box.getAttribute("data-out")) || 0
      };
    }

    function update() {
      var r = getRates();
      var inTok = Math.max(0, parseFloat(inEl.value) || 0);
      var outTok = Math.max(0, parseFloat(outEl.value) || 0);
      var reqDay = Math.max(0, parseFloat(reqEl.value) || 0);
      var res = calcCost(r.inRate, r.outRate, inTok, outTok, reqDay);
      box.querySelector("[data-out-req]").textContent = fmtUSD(res.perReq);
      box.querySelector("[data-out-day]").textContent = fmtUSD(res.daily);
      box.querySelector("[data-out-month]").textContent = fmtUSD(res.monthly);
      box.querySelector("[data-out-year]").textContent = fmtUSD(res.yearly);
    }

    [selectEl, inEl, outEl, reqEl].forEach(function (el) {
      if (el) el.addEventListener("input", update);
      if (el) el.addEventListener("change", update);
    });
    bindPresets(box, update);
    update();
  });

  // 2) Side-by-side comparison calculator
  document.querySelectorAll("[data-calc='compare']").forEach(function (box) {
    var inEl = box.querySelector("[data-in-tok]");
    var outEl = box.querySelector("[data-out-tok]");
    var reqEl = box.querySelector("[data-req-day]");
    var aIn = parseFloat(box.getAttribute("data-a-in")) || 0;
    var aOut = parseFloat(box.getAttribute("data-a-out")) || 0;
    var bIn = parseFloat(box.getAttribute("data-b-in")) || 0;
    var bOut = parseFloat(box.getAttribute("data-b-out")) || 0;
    var aName = box.getAttribute("data-a-name") || "Model A";
    var bName = box.getAttribute("data-b-name") || "Model B";

    function update() {
      var inTok = Math.max(0, parseFloat(inEl.value) || 0);
      var outTok = Math.max(0, parseFloat(outEl.value) || 0);
      var reqDay = Math.max(0, parseFloat(reqEl.value) || 0);
      var resA = calcCost(aIn, aOut, inTok, outTok, reqDay);
      var resB = calcCost(bIn, bOut, inTok, outTok, reqDay);
      box.querySelector("[data-a-month]").textContent = fmtUSD(resA.monthly);
      box.querySelector("[data-b-month]").textContent = fmtUSD(resB.monthly);
      var diff = Math.abs(resA.monthly - resB.monthly);
      var verdictEl = box.querySelector("[data-verdict]");
      if (Math.abs(resA.monthly - resB.monthly) < 1e-9) {
        verdictEl.textContent = "Same monthly cost";
      } else if (resA.monthly < resB.monthly) {
        var pct = resB.monthly > 0 ? ((resB.monthly - resA.monthly) / resB.monthly * 100).toFixed(1) : "0";
        verdictEl.textContent = aName + " saves " + fmtUSD(diff) + "/mo (" + pct + "% cheaper)";
      } else {
        var pct2 = resA.monthly > 0 ? ((resA.monthly - resB.monthly) / resA.monthly * 100).toFixed(1) : "0";
        verdictEl.textContent = bName + " saves " + fmtUSD(diff) + "/mo (" + pct2 + "% cheaper)";
      }
    }

    [inEl, outEl, reqEl].forEach(function (el) {
      if (el) el.addEventListener("input", update);
    });
    bindPresets(box, update);
    update();
  });

  // 3) Live pricing table search, filter & sort
  var table = document.getElementById("models-table");
  if (table) {
    var tbody = table.querySelector("tbody");
    var rows = Array.prototype.slice.call(tbody.querySelectorAll("tr"));
    var searchEl = document.getElementById("filter-search");
    var providerEl = document.getElementById("filter-provider");
    var sortEl = document.getElementById("filter-sort");
    var countEl = document.getElementById("visible-count");

    function applyTable() {
      var q = (searchEl.value || "").trim().toLowerCase();
      var prov = providerEl.value;
      var sortBy = sortEl.value;

      var visible = rows.filter(function (tr) {
        var hay = tr.getAttribute("data-search") || "";
        var p = tr.getAttribute("data-provider") || "";
        var free = tr.getAttribute("data-free") === "1";
        if (q && hay.indexOf(q) === -1) return false;
        if (prov === "__free__" && !free) return false;
        if (prov && prov !== "__free__" && p !== prov) return false;
        return true;
      });

      visible.sort(function (a, b) {
        if (sortBy === "in_asc") return parseFloat(a.getAttribute("data-in")) - parseFloat(b.getAttribute("data-in"));
        if (sortBy === "out_asc") return parseFloat(a.getAttribute("data-out")) - parseFloat(b.getAttribute("data-out"));
        if (sortBy === "ctx_desc") return parseFloat(b.getAttribute("data-ctx")) - parseFloat(a.getAttribute("data-ctx"));
        return parseInt(a.getAttribute("data-rank"), 10) - parseInt(b.getAttribute("data-rank"), 10);
      });

      var frag = document.createDocumentFragment();
      visible.forEach(function (tr) { frag.appendChild(tr); });
      tbody.innerHTML = "";
      tbody.appendChild(frag);
      if (countEl) countEl.textContent = visible.length;
    }

    [searchEl, providerEl, sortEl].forEach(function (el) {
      if (el) {
        el.addEventListener("input", applyTable);
        el.addEventListener("change", applyTable);
      }
    });
  }
})();