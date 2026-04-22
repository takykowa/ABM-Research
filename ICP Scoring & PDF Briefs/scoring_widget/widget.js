/**
 * ABM ICP Scoring Widget [KTV]
 * Renders account table + detail panel from JSON data.
 * Data source: loaded via window.ACCOUNTS_DATA or fetch from /api/scores
 */

let accounts = [];
let sortKey = "score";
let sortAsc = false;

const COLORS = {
  technographic: "#4361ee",
  firmographic:  "#7209b7",
  pain_points:   "#1b7a4e",
  psychographic: "#8B6914",
  timing:        "#c1121f",
};

const TIER_CLASS = {
  "Hot":     "bar-hot",
  "Warm":    "bar-warm",
  "Nurture": "bar-nurture",
  "Monitor": "bar-monitor",
};

const URG_CLASS = {
  "High":    "urg-high",
  "Medium":  "urg-medium",
  "Low":     "urg-low",
  "Monitor": "urg-monitor",
};

// ── Bootstrap ─────────────────────────────────────────────────────────────────

document.addEventListener("DOMContentLoaded", () => {
  // Try window-injected data first (Jinja/Python render), then sample data
  accounts = window.ACCOUNTS_DATA || getSampleData();
  render();
});

function render() {
  renderSummary();
  renderTable(getFiltered());
}

// ── Summary bar ───────────────────────────────────────────────────────────────

function renderSummary() {
  const counts = { Hot: 0, Warm: 0, Nurture: 0, Monitor: 0 };
  accounts.forEach(a => {
    const key = tierKey(a.tier);
    if (counts[key] !== undefined) counts[key]++;
  });

  document.getElementById("summaryBar").innerHTML = `
    <div class="summary-pill pill-hot">
      <span class="count">${counts.Hot}</span>
      <span class="label">🔴 Hot</span>
    </div>
    <div class="summary-pill pill-warm">
      <span class="count">${counts.Warm}</span>
      <span class="label">🟠 Warm</span>
    </div>
    <div class="summary-pill pill-nurture">
      <span class="count">${counts.Nurture}</span>
      <span class="label">🟡 Nurture</span>
    </div>
    <div class="summary-pill pill-monitor">
      <span class="count">${counts.Monitor}</span>
      <span class="label">⚪ Monitor</span>
    </div>
  `;
}

// ── Table ─────────────────────────────────────────────────────────────────────

function renderTable(data) {
  const tbody = document.getElementById("tableBody");
  tbody.innerHTML = data.map(a => `
    <tr onclick="openDetail('${escHtml(a.name)}')">
      <td><strong>${escHtml(a.name)}</strong></td>
      <td><span style="font-size:12px;color:#6674a0;">${escHtml(a.region)}</span></td>
      <td><span style="font-size:12px;">${escHtml(a.partner_alignment || "")}</span></td>
      <td>
        <div class="score-bar-wrap">
          <div class="score-bar-bg">
            <div class="score-bar-fill ${TIER_CLASS[tierKey(a.tier)] || 'bar-monitor'}"
                 style="width:${a.total}%"></div>
          </div>
          <span class="score-num">${a.total}</span>
        </div>
      </td>
      <td><span class="tier-badge">${escHtml(a.tier)}</span></td>
      <td>
        <span class="urgency-tag ${URG_CLASS[urgKey(a.urgency)] || 'urg-monitor'}">
          ${escHtml(shortUrgency(a.urgency))}
        </span>
      </td>
      <td>
        <button class="action-btn" onclick="event.stopPropagation(); openDetail('${escHtml(a.name)}')">
          View brief
        </button>
      </td>
    </tr>
  `).join("");
}

// ── Detail panel ──────────────────────────────────────────────────────────────

function openDetail(name) {
  const a = accounts.find(x => x.name === name);
  if (!a) return;

  const tk = tierKey(a.tier);
  const inner = document.getElementById("detailInner");
  inner.innerHTML = `
    <!-- Score header -->
    <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:20px;">
      <div>
        <div style="font-size:42px; font-weight:800; line-height:1; color:#1a1a2e;">
          ${a.total}
          <span style="font-size:18px; color:#aaa; font-weight:400;">/100</span>
        </div>
        <div style="font-size:12px; color:#6674a0; margin-top:2px;">ICP score</div>
      </div>
      <div style="background:#e8ebf8; border-radius:20px; padding:8px 16px; font-size:13px; font-weight:600; color:#3a4a7e;">
        Engagement priority: ${a.engagement_priority}/10
      </div>
    </div>

    <!-- 5-dimension bars -->
    <div class="detail-section">
      ${dimensionBar("Technographic",    a.technographic, 30, COLORS.technographic)}
      ${dimensionBar("Firmographic",     a.firmographic,  25, COLORS.firmographic)}
      ${dimensionBar("Pain points",      a.pain_points,   25, COLORS.pain_points)}
      ${dimensionBar("Psychographic",    a.psychographic, 20, COLORS.psychographic)}
      ${dimensionBar("Timing / Triggers",a.timing || 0,   20, COLORS.timing)}
    </div>

    <!-- Tags -->
    ${a.tags && a.tags.length ? `
    <div style="margin-bottom:18px; display:flex; flex-wrap:wrap; gap:8px;">
      ${a.tags.map(t => `
        <span style="background:#f0f2ff; border-radius:20px; padding:5px 12px; font-size:12px; color:#3a4a7e; border:1px solid #d8ddf8;">
          ${escHtml(t)}
        </span>
      `).join("")}
    </div>` : ""}

    <!-- Urgency -->
    <div class="detail-section">
      <h3>Urgency</h3>
      <p style="font-weight:600;">${escHtml(a.urgency || "—")}</p>
    </div>

    <!-- Focus -->
    <div class="detail-section">
      <h3>Strategic Focus</h3>
      <p>${escHtml(a.focus || "—")}</p>
    </div>

    ${a.comment ? `
    <div class="detail-section">
      <h3>Strategic Notes</h3>
      <p style="font-size:12px; color:#555;">${escHtml(a.comment)}</p>
    </div>` : ""}

    ${a.hooks && a.hooks.length ? `
    <div class="detail-section">
      <h3>Outreach Hooks</h3>
      ${a.hooks.map((h, i) => `
        <div style="border-left:3px solid #3a4a7e; padding:8px 12px; margin-bottom:8px; font-size:13px; line-height:1.6; background:#f8f9ff; border-radius:0 6px 6px 0;">
          <div style="font-size:10px;color:#6674a0;font-weight:700;margin-bottom:3px;">HOOK ${i+1}</div>
          ${escHtml(h)}
        </div>
      `).join("")}
    </div>` : ""}

    ${a.contacts && a.contacts.length ? `
    <div class="detail-section">
      <h3>Decision Makers</h3>
      ${a.contacts.slice(0, 3).map(c => `
        <div style="display:flex;align-items:center;gap:10px;padding:8px;background:#f8f9ff;border-radius:8px;margin-bottom:6px;border:1px solid #e8ebf8;">
          <div style="width:34px;height:34px;border-radius:50%;background:linear-gradient(135deg,#1a1a2e,#0f3460);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;flex-shrink:0;">
            ${escHtml((c.name || "?")[0])}
          </div>
          <div>
            <div style="font-size:13px;font-weight:600;">${escHtml(c.name)}</div>
            <div style="font-size:11px;color:#6674a0;">${escHtml(c.title)}</div>
            ${c.email ? `<div style="font-size:11px;color:#3a4a7e;">✉ ${escHtml(c.email)}</div>` : ""}
          </div>
        </div>
      `).join("")}
    </div>` : ""}
  `;

  document.getElementById("detailPanel").style.display = "block";
}

function closeDetail() {
  document.getElementById("detailPanel").style.display = "none";
}

function dimensionBar(label, score, max, color) {
  const pct = Math.round((score / max) * 100);
  return `
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:12px;">
      <div style="width:130px; font-size:13px; color:#333; flex-shrink:0;">${label} (${max})</div>
      <div style="flex:1; height:8px; background:#e8ebf8; border-radius:4px; overflow:hidden;">
        <div style="width:${pct}%; height:100%; background:${color}; border-radius:4px; transition:width .4s;"></div>
      </div>
      <div style="width:42px; text-align:right; font-size:13px; font-weight:700; color:${color};">
        ${score}/${max}
      </div>
    </div>
  `;
}

// ── Filter & sort ─────────────────────────────────────────────────────────────

function getFiltered() {
  const q      = (document.getElementById("search")?.value || "").toLowerCase();
  const tier   = document.getElementById("tierFilter")?.value || "";
  const region = document.getElementById("regionFilter")?.value || "";

  let data = accounts.filter(a => {
    if (q && !a.name.toLowerCase().includes(q)) return false;
    if (tier   && !a.tier.includes(tier))   return false;
    if (region && !a.region.includes(region)) return false;
    return true;
  });

  data.sort((a, b) => {
    let va = a[sortKey === "score" ? "total" : sortKey] || "";
    let vb = b[sortKey === "score" ? "total" : sortKey] || "";
    if (typeof va === "string") va = va.toLowerCase();
    if (typeof vb === "string") vb = vb.toLowerCase();
    if (va < vb) return sortAsc ? -1 : 1;
    if (va > vb) return sortAsc ? 1 : -1;
    return 0;
  });

  return data;
}

function filterAccounts() { renderTable(getFiltered()); }

function sortBy(key) {
  if (sortKey === key) sortAsc = !sortAsc;
  else { sortKey = key; sortAsc = false; }
  renderTable(getFiltered());
}

// ── Utilities ─────────────────────────────────────────────────────────────────

function tierKey(tier)    { return (tier || "").replace(/[🔴🟠🟡⚪]\s*/u, "").trim(); }
function urgKey(urgency)  { return (urgency || "").split("—")[0].trim(); }
function shortUrgency(u)  { return (u || "").split("—")[0].trim(); }
function escHtml(s)       { return String(s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }

// ── Sample data (used when no real data injected) ─────────────────────────────

function getSampleData() {
  return [
    {
      name: "Technical University of Munich (TUM)",
      region: "DACH region",
      partner_alignment: "Canvas official partnership",
      focus: "SIS legacy disruption; high-volume research powerhouse",
      comment: "Strategic entry point for Orchestrated Campus model",
      total: 92, technographic: 25, firmographic: 25, pain_points: 22, psychographic: 16, timing: 20,
      engagement_priority: 10,
      tier: "🔴 Hot", urgency: "High — engage this week",
      tags: ["Canvas ecosystem member", "Fragmented EdTech / data silos", "10k+ exam capacity need", "Constructor fit: Tech · Knowledge", "Academic-enterprise bridge mindset", "🚨 Active RFP / tender"],
      hooks: [], contacts: [],
    },
    {
      name: "ETH Zurich",
      region: "DACH region",
      partner_alignment: "Canvas official partnership",
      focus: "Primary partner for Quantum computing benchmarks",
      comment: "",
      total: 79, technographic: 25, firmographic: 20, pain_points: 15, psychographic: 15, timing: 15,
      engagement_priority: 9,
      tier: "🟠 Warm", urgency: "High — engage this week",
      tags: ["Canvas ecosystem member", "Constructor fit: Tech · Knowledge", "Academic-enterprise bridge mindset", "👤 Leadership change detected"],
      hooks: [], contacts: [],
    },
    {
      name: "EPFL Lausanne",
      region: "DACH region",
      partner_alignment: "Canvas official partnership",
      focus: "Robotics/AI; high-stakes technical environment",
      comment: "",
      total: 68, technographic: 25, firmographic: 18, pain_points: 10, psychographic: 15, timing: 0,
      engagement_priority: 7,
      tier: "🟠 Warm", urgency: "Medium — engage this month",
      tags: ["Canvas ecosystem member", "Constructor fit: Tech · Knowledge", "Innovation Factory appetite"],
      hooks: [], contacts: [],
    },
    {
      name: "Leuphana University Lüneburg",
      region: "DACH region",
      partner_alignment: "Board of Governors connection",
      focus: "Sustainable digital transformation; pilot for Orchestrated Campus",
      comment: "",
      total: 50, technographic: 10, firmographic: 10, pain_points: 20, psychographic: 15, timing: 0,
      engagement_priority: 5,
      tier: "🟡 Nurture", urgency: "Low — add to nurture sequence",
      tags: ["Academic-enterprise bridge mindset", "Personalisation at scale", "Innovation Factory appetite"],
      hooks: [], contacts: [],
    },
  ];
}
