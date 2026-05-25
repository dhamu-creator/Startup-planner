document.addEventListener("DOMContentLoaded", () => {
  // UI Elements
  const elements = {
    idea: document.getElementById("idea"),
    language: document.getElementById("language"),
    analyzeBtn: document.getElementById("analyze"),
    exportPdf: document.getElementById("exportPdf"),
    upload: document.getElementById("upload"),
    analyzeUploadBtn: document.getElementById("analyzeUpload"),
    status: document.getElementById("status"),
    result: document.getElementById("result"),

    authEmail: document.getElementById("authEmail"),
    authPass: document.getElementById("authPassword"),
    authLogin: document.getElementById("authLogin"),
    authRegister: document.getElementById("authRegister"),
    authLogout: document.getElementById("authLogout"),
    authResult: document.getElementById("authResult"),

    competitiveBtn: document.getElementById("competitive"),
    competitiveResult: document.getElementById("competitiveResult"),

    reportTitle: document.getElementById("reportTitle"),
    reportSections: document.getElementById("reportSections"),
    buildReportBtn: document.getElementById("buildReport"),

    metricTotal: document.getElementById("metricTotal"),
    metricLatency: document.getElementById("metricLatency"),
    metricChart: document.getElementById("metricChart"),

    mode: document.getElementById("mode"),
    bmcContainer: document.getElementById("bmcContainer"),
    brandContainer: document.getElementById("brandContainer"),
    brandNames: document.getElementById("brandNames"),
    brandPalette: document.getElementById("brandPalette"),
    brandLogo: document.getElementById("brandLogo"),

    financeContainer: document.getElementById("financeContainer"),
    financeChartCanvas: document.getElementById("financeChart")
  };

  let authToken = localStorage.getItem("startup_auth_token");

  // Initialize UI State
  if (authToken) {
    if (elements.authLogin) elements.authLogin.style.display = "none";
    if (elements.authRegister) elements.authRegister.style.display = "none";
    if (elements.authLogout) elements.authLogout.style.display = "inline-flex";
  }

  const setStatus = (msg, isError = false) => {
    if (!elements.status) return;
    elements.status.textContent = msg;
    elements.status.hidden = !msg;
    elements.status.style.color = isError ? "var(--accent-danger)" : "var(--accent-glow)";
  };

  const renderMarkdown = (container, text) => {
    if (typeof marked !== 'undefined') {
      container.innerHTML = marked.parse(text);
    } else {
      container.textContent = text;
    }
    container.hidden = false;
  };

  // --- Authentication ---
  const handleAuth = async (endpoint, payload) => {
    try {
      setStatus("Authenticating...");
      const res = await fetch(`/api/auth/${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await res.json();

      if (res.ok) {
        if (data.access_token) {
          authToken = data.access_token;
          localStorage.setItem("startup_auth_token", authToken);
          if (elements.authLogout) elements.authLogout.style.display = "inline-flex";
          if (elements.authLogin) elements.authLogin.style.display = "none";
          if (elements.authRegister) elements.authRegister.style.display = "none";
        }
        if (elements.authResult) {
          elements.authResult.textContent = data.message || "Success";
          elements.authResult.hidden = false;
        }
        setStatus("");
      } else {
        throw new Error(data.detail || "Auth failed");
      }
    } catch (err) {
      setStatus(err.message, true);
    }
  };

  if (elements.authLogin) elements.authLogin.onclick = () => handleAuth("login", { email: elements.authEmail.value, password: elements.authPass.value });
  if (elements.authRegister) elements.authRegister.onclick = () => handleAuth("register", { email: elements.authEmail.value, password: elements.authPass.value, full_name: "User" });

  if (elements.authLogout) elements.authLogout.onclick = () => {
    authToken = null;
    localStorage.removeItem("startup_auth_token");
    elements.authLogout.style.display = "none";
    elements.authLogin.style.display = "inline-flex";
    elements.authRegister.style.display = "inline-flex";
    elements.authResult.hidden = true;
  };

  // --- Core Analysis ---
  if (elements.analyzeBtn) elements.analyzeBtn.onclick = async () => {
    const idea = elements.idea.value.trim();
    if (!idea) return setStatus("Please enter an idea", true);

    try {
      setStatus("Synthesizing Strategy...");
      elements.result.hidden = true;
      if (elements.exportPdf) elements.exportPdf.style.display = "none";

      const res = await fetch("/api/analyze", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(authToken && { "Authorization": `Bearer ${authToken}` })
        },
        body: JSON.stringify({
          idea,
          language: elements.language.value,
          mode: elements.mode ? elements.mode.value : "Standard"
        })
      });

      const data = await res.json();
      if (res.ok) {
        elements.result.dataset.lastRaw = data.result;

        const bmcData = extractBMC(data.result);
        if (bmcData) renderBMC(bmcData);
        else elements.bmcContainer.hidden = true;

        const brandData = extractBrand(data.result);
        if (brandData) renderBrand(brandData);
        else elements.brandContainer.hidden = true;

        const finData = extractFinancials(data.result);
        if (finData) renderFinancials(finData);
        else elements.financeContainer.hidden = true;

        if (window.pitchDeck) {
          window.pitchDeck.setData(data.result.replace(/```json[\s\S]*?```/g, ''), brandData, finData);
        }

        if (elements.exportPdf) elements.exportPdf.style.display = "block";

        renderMarkdown(elements.result, data.result.replace(/```json[\s\S]*?```/g, ''));
        updateMetrics();
        setStatus("");
      } else {
        throw new Error(data.detail || "Analysis failed");
      }
    } catch (err) {
      setStatus(err.message, true);
    }
  };

  // --- Competitive Intelligence ---
  if (elements.competitiveBtn) elements.competitiveBtn.onclick = async () => {
    const idea = elements.idea.value.trim();
    if (!idea) return setStatus("Enter an idea first", true);

    try {
      setStatus("Scanning Ecosystem...");
      elements.competitiveResult.hidden = true;
      const res = await fetch("/api/analyze/competitive", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ idea, language: elements.language.value })
      });

      const data = await res.json();
      if (res.ok) {
        renderCompetitiveData(data);
        setStatus("");
      } else {
        throw new Error(data.detail || "Competitor scan failed");
      }
    } catch (err) {
      setStatus(err.message, true);
    }
  };

  const renderCompetitiveData = (data) => {
    let html = `<div class="competitive-report">
            <h3>Market Summary</h3>
            <p>${data.summary}</p>
            <div class="swot-grid">
                <div class="swot-card swot-strengths"><h4>Strengths</h4><ul>${(data.swot.strengths || []).map(s => `<li>${s}</li>`).join('')}</ul></div>
                <div class="swot-card swot-weaknesses"><h4>Weaknesses</h4><ul>${(data.swot.weaknesses || []).map(w => `<li>${w}</li>`).join('')}</ul></div>
                <div class="swot-card swot-opportunities"><h4>Opportunities</h4><ul>${(data.swot.opportunities || []).map(o => `<li>${o}</li>`).join('')}</ul></div>
                <div class="swot-card swot-threats"><h4>Threats</h4><ul>${(data.swot.threats || []).map(t => `<li>${t}</li>`).join('')}</ul></div>
            </div>`;
    if (data.table_data) {
      html += `<h3>Strategic Comparison</h3>
            <table>
                <thead><tr><th>Entity</th><th>Advantage</th><th>Primary Focus</th></tr></thead>
                <tbody>${data.table_data.map(row => `<tr><td>${row.name}</td><td>${row.advantage}</td><td>${row.focus}</td></tr>`).join('')}</tbody>
            </table>`;
    }
    html += `</div>`;
    elements.competitiveResult.innerHTML = html;
    elements.competitiveResult.hidden = false;
  };

  // --- Strategic PDF Export ---
  if (elements.exportPdf) elements.exportPdf.onclick = async () => {
    try {
      setStatus("Preparing Report...");
      const lastResult = elements.result.dataset.lastRaw;
      const idea = elements.idea.value.trim();

      const bmc = extractBMC(lastResult);
      const brand = extractBrand(lastResult);
      const financials = extractFinancials(lastResult);

      let chartImage = null;
      if (elements.financeChartCanvas) {
        chartImage = elements.financeChartCanvas.toDataURL("image/png");
      }

      const res = await fetch("/api/analyze/pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          idea,
          analysis: lastResult.replace(/```json[\s\S]*?```/g, ''),
          bmc, brand, financials, chart_image: chartImage
        })
      });

      if (res.ok) {
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `${idea.replace(/\s+/g, '_')}_Strategic_Report.pdf`;
        a.click();
        setStatus("");
      } else {
        throw new Error("Export failed");
      }
    } catch (err) {
      setStatus(err.message, true);
    }
  };

  // --- Artifact Report Builder (Legacy) ---
  if (elements.buildReportBtn) elements.buildReportBtn.onclick = async () => {
    try {
      const sections = JSON.parse(elements.reportSections.value);
      setStatus("Generating PDF...");
      const res = await fetch("/api/report/pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: elements.reportTitle.value, sections })
      });

      if (res.ok) {
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "Report.pdf";
        a.click();
        setStatus("");
      }
    } catch (err) {
      setStatus("Check your JSON format", true);
    }
  };

  // --- Metrics ---
  const updateMetrics = async () => {
    try {
      const res = await fetch("/api/metrics/summary");
      const data = await res.json();
      if (res.ok) {
        if (elements.metricTotal) elements.metricTotal.textContent = data.total_analyses;
        if (elements.metricLatency) elements.metricLatency.textContent = `${data.average_latency_ms}ms`;
        renderChart(data.last_7_days);
      }
    } catch (err) {
      console.error("Metrics failed", err);
    }
  };

  const renderChart = (days) => {
    if (!days || !days.length || !elements.metricChart) return;
    const max = Math.max(...days.map(d => d.count), 1);
    elements.metricChart.innerHTML = days.map(d => `
            <div class="bar" style="height: ${(d.count / max) * 100}%" title="${d.date}: ${d.count}"></div>
        `).join('');
  };

  const extractBMC = (text) => {
    try {
      const match = text.match(/```json([\s\S]*?)```/);
      if (match) {
        const parsed = JSON.parse(match[1]);
        return parsed.bmc || null;
      }
    } catch (e) { console.error("BMC Parse Error", e); }
    return null;
  };

  const extractBrand = (text) => {
    try {
      const match = text.match(/```json([\s\S]*?)```/);
      if (match) {
        const parsed = JSON.parse(match[1]);
        return parsed.brand || null;
      }
    } catch (e) { console.error("Brand Parse Error", e); }
    return null;
  };

  const renderBMC = (bmc) => {
    if (!bmc) return;
    Object.keys(bmc).forEach(key => {
      const el = document.getElementById(`bmc_${key}`);
      if (el) {
        const items = Array.isArray(bmc[key]) ? bmc[key] : [bmc[key]];
        el.innerHTML = items.map(item => `<li>${item}</li>`).join('');
      }
    });
    elements.bmcContainer.hidden = false;
  };

  const renderBrand = (brand) => {
    if (!brand) return;
    if (elements.brandNames && brand.name_suggestions) {
      const names = Array.isArray(brand.name_suggestions) ? brand.name_suggestions : [brand.name_suggestions];
      elements.brandNames.innerHTML = names.map(name => `<span class="brand-name-chip">${name}</span>`).join('');
    }
    if (elements.brandPalette && brand.color_palette) {
      const colors = Array.isArray(brand.color_palette) ? brand.color_palette : [brand.color_palette];
      elements.brandPalette.innerHTML = colors.map(color => `<div class="color-swatch" style="background: ${color}" title="${color}">${color}</div>`).join('');
    }
    if (elements.brandLogo && brand.logo_concept) elements.brandLogo.textContent = brand.logo_concept;
    elements.brandContainer.hidden = false;
  };

  const extractFinancials = (text) => {
    try {
      const match = text.match(/```json([\s\S]*?)```/);
      if (match) {
        const parsed = JSON.parse(match[1]);
        return parsed.financials || null;
      }
    } catch (e) { console.error("Financial Parse Error", e); }
    return null;
  };

  let financialChart = null;
  const renderFinancials = (fin) => {
    if (!fin || !elements.financeChartCanvas) return;
    const ctx = elements.financeChartCanvas.getContext('2d');
    if (financialChart) financialChart.destroy();
    financialChart = new Chart(ctx, {
      type: 'line',
      data: {
        labels: fin.months,
        datasets: [
          {
            label: 'Revenue',
            data: fin.revenue,
            borderColor: '#00e676',
            backgroundColor: 'rgba(0, 230, 118, 0.1)',
            fill: true,
            tension: 0.4
          },
          {
            label: 'Expenses',
            data: fin.expenses,
            borderColor: '#ff4d4d',
            backgroundColor: 'rgba(255, 77, 77, 0.1)',
            fill: true,
            tension: 0.4
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { labels: { color: '#fff' } } },
        scales: {
          y: { grid: { color: 'rgba(255,255,255,0.1)' }, ticks: { color: '#888' } },
          x: { grid: { display: false }, ticks: { color: '#888' } }
        }
      }
    });
    elements.financeContainer.hidden = false;
  };

  updateMetrics();
});
