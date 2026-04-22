const STORAGE_KEY = "abm_tasks_state";

let state = {};

async function loadState() {
  return new Promise(resolve => {
    chrome.storage.local.get(STORAGE_KEY, data => {
      state = data[STORAGE_KEY] || {};
      resolve();
    });
  });
}

async function saveState() {
  return new Promise(resolve => {
    chrome.storage.local.set({ [STORAGE_KEY]: state }, resolve);
  });
}

function getItemState(itemId, defaultDone) {
  return itemId in state ? state[itemId] : defaultDone;
}

function calcProgress(section) {
  const items = section.items;
  const done = items.filter(item => getItemState(item.id, item.done)).length;
  return { done, total: items.length, pct: Math.round((done / items.length) * 100) };
}

function getBadge(done, total) {
  const pct = Math.round((done / total) * 100);
  if (pct === 100) return { cls: "badge-done", label: "Готово" };
  if (pct > 0) return { cls: "badge-progress", label: `${done}/${total}` };
  return { cls: "badge-todo", label: `0/${total}` };
}

function renderSection(section) {
  const { done, total, pct } = calcProgress(section);
  const badge = getBadge(done, total);
  const collapsed = state[`__collapsed_${section.id}`] || false;

  const div = document.createElement("div");
  div.className = `section${collapsed ? " collapsed" : ""}`;
  div.dataset.sectionId = section.id;

  div.innerHTML = `
    <div class="section-header" data-toggle="${section.id}">
      <div class="section-title-row">
        <span class="section-title">${section.title}</span>
        <span class="section-badge ${badge.cls}">${badge.label}</span>
      </div>
      <span class="section-chevron">▾</span>
    </div>
    <div class="section-mini-bar">
      <div class="section-mini-fill" style="width: ${pct}%"></div>
    </div>
    <div class="section-body">
      ${section.items.map(item => renderItem(item)).join("")}
    </div>
  `;

  div.querySelector(".section-header").addEventListener("click", () => toggleSection(section.id));

  div.querySelectorAll(".task-item").forEach(el => {
    el.addEventListener("click", () => toggleItem(el.dataset.itemId));
  });

  return div;
}

function renderItem(item) {
  const checked = getItemState(item.id, item.done);
  return `
    <div class="task-item${checked ? " checked" : ""}" data-item-id="${item.id}">
      <div class="task-checkbox"></div>
      <span class="task-text">${item.text}</span>
    </div>
  `;
}

async function toggleItem(itemId) {
  const currentSection = TASKS.flatMap(s => s.items).find(i => i.id === itemId);
  const current = getItemState(itemId, currentSection?.done || false);
  state[itemId] = !current;
  await saveState();
  render();
}

async function toggleSection(sectionId) {
  const key = `__collapsed_${sectionId}`;
  state[key] = !state[key];
  await saveState();
  render();
}

function calcOverall() {
  const allItems = TASKS.flatMap(s => s.items);
  const done = allItems.filter(item => getItemState(item.id, item.done)).length;
  return { done, total: allItems.length, pct: Math.round((done / allItems.length) * 100) };
}

function render() {
  const { done, total, pct } = calcOverall();

  document.getElementById("overallPercent").textContent = `${pct}%`;
  document.getElementById("overallFill").style.width = `${pct}%`;
  document.getElementById("overallCounts").textContent = `${done} / ${total} задач выполнено`;

  const container = document.getElementById("sections");
  container.innerHTML = "";
  TASKS.forEach(section => container.appendChild(renderSection(section)));
}

document.getElementById("btnReset").addEventListener("click", async () => {
  if (confirm("Сбросить весь прогресс к начальному состоянию?")) {
    state = {};
    await saveState();
    render();
  }
});

(async () => {
  await loadState();
  render();
})();
