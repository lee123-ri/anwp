let workbench = null;
let activeTab = "board";
let query = "";

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function matches(text) {
  return !query || text.toLowerCase().includes(query);
}

function linkToFile(path, label, repo) {
  const a = el("a", "file-link", label);
  a.href = `${repo}/blob/main/${path}`;
  a.target = "_blank";
  a.rel = "noopener";
  return a;
}

function renderBoard() {
  const view = document.getElementById("view-board");
  view.replaceChildren();
  const statuses = ["待认领", "进行中", "待验收", "已完成"];
  const groups = statuses.map((status) => ({
    status,
    items: workbench.tasks.filter((t) => t.status === status && matches(`${t.id} ${t.title} ${t.owner} ${t.accept}`)),
  }));

  for (const group of groups) {
    const column = el("div", "column");
    const heading = el("h2", "column-title", group.status);
    heading.append(el("span", "count", String(group.items.length)));
    column.append(heading);
    for (const task of group.items) {
      const card = el("article", "card");
      const title = el("h3", "card-title", task.title);
      title.prepend(el("span", "task-id", `${task.id} `));
      card.append(title);
      card.append(el("div", "owner", `owner: ${task.owner || "未认领"}`));
      const command = el("code", "command", task.accept || "缺少验收命令");
      const commandRow = el("div", "command-row");
      commandRow.append(el("span", "label", "验收"));
      commandRow.append(command);
      const copy = el("button", "copy", "复制");
      copy.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(task.accept || "");
          copy.textContent = "已复制";
          setTimeout(() => { copy.textContent = "复制"; }, 1500);
        } catch (e) {
          copy.textContent = "手动复制";
        }
      });
      commandRow.append(copy);
      card.append(commandRow);
      if (task.artifact) {
        card.append(el("div", "artifact", "产物："));
        card.append(linkToFile(task.artifact, task.artifact, workbench.repo));
      }
      column.append(card);
    }
    view.append(column);
  }
}

function renderDecisions() {
  const view = document.getElementById("view-decisions");
  view.replaceChildren();
  for (const item of workbench.decisions.filter((d) => matches(`${d.id} ${d.title} ${d.context} ${d.decision}`))) {
    const card = el("article", "card wide");
    const title = el("h3", "card-title", item.title);
    title.prepend(el("span", "task-id", `${item.id} `));
    card.append(title);
    card.append(el("div", "meta-line", `${item.date}${item.supersedes && item.supersedes !== "无" ? ` · 取代 ${item.supersedes}` : ""}`));
    card.append(el("p", "", item.context));
    const decision = el("p", "decision", item.decision);
    card.append(decision);
    view.append(card);
  }
}

function renderSolutions() {
  const view = document.getElementById("view-solutions");
  view.replaceChildren();
  for (const item of workbench.solutions.filter((s) => matches(`${s.id} ${s.title} ${s.lesson}`))) {
    const card = el("article", "card wide");
    card.append(el("h3", "card-title", item.title));
    card.append(el("blockquote", "lesson", item.lesson || "缺少一句话教训"));
    card.append(el("div", "meta-line", item.task ? `关联任务：${item.task}` : "未关联任务"));
    card.append(linkToFile(item.path, "查看原文", workbench.repo));
    view.append(card);
  }
}

function render() {
  if (!workbench) return;
  renderBoard();
  renderDecisions();
  renderSolutions();
}

function showError(message) {
  const view = document.getElementById("view-board");
  view.replaceChildren(el("div", "error", message));
}

document.getElementById("tabs").addEventListener("click", (event) => {
  const button = event.target.closest(".tab");
  if (!button) return;
  activeTab = button.dataset.tab;
  document.querySelectorAll(".tab").forEach((tab) => tab.classList.toggle("active", tab === button));
  document.querySelectorAll(".view").forEach((view) => view.classList.toggle("hidden", view.id !== `view-${activeTab}`));
});

document.getElementById("search").addEventListener("input", (event) => {
  query = event.target.value.trim().toLowerCase();
  render();
});

fetch("data/workbench.json")
  .then((response) => {
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return response.json();
  })
  .then((data) => {
    workbench = data;
    document.getElementById("generated").textContent = `快照：${data.generated_at}`;
    document.getElementById("repo-link").href = data.repo;
    render();
  })
  .catch(() => showError("读不到 data/workbench.json。请在仓库根目录运行 python3 scripts/build_data.py，再用本地 HTTP 服务打开本页。"));
