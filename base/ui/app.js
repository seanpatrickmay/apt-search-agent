// Apartment search page. Polls /api/state and renders it; posts chat messages and criteria edits.
// The baseline gets the chat only (body.chat-only); agents with harness controls also get map, table, criteria.
"use strict";

const $ = (sel) => document.querySelector(sel);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const money = (n) => (n == null ? "?" : "$" + Number(n).toLocaleString("en-US"));
// Light formatting for the assistant's text: **bold** only. Everything else stays plain.
const bold = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");
function fmt(text) {
  const lines = String(text ?? "").split("\n");
  const out = [];
  for (let i = 0; i < lines.length; i++) {
    const bullet = lines[i].match(/^(\s*)[-*•]\s+(.*)$/);
    if (bullet) { out.push(`${bullet[1]}• ${bold(bullet[2])}`); continue; }
    if (!lines[i].trim().startsWith("|")) { out.push(bold(lines[i])); continue; }
    const rows = [];
    while (i < lines.length && lines[i].trim().startsWith("|")) rows.push(lines[i++]);
    i--;
    const cells = (r) => r.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
    const body = rows.filter((r) => !/^\s*\|[\s:|-]+\|?\s*$/.test(r)).map(cells);
    if (!body.length) continue;
    const [head, ...rest] = rows.length > 1 && /^\s*\|[\s:|-]+\|?\s*$/.test(rows[1]) ? body : [null, ...body];
    out.push('<table class="md">' + (head ? "<tr>" + head.map((c) => `<th>${bold(c)}</th>`).join("") + "</tr>" : "") +
      rest.map((r) => "<tr>" + r.map((c) => `<td>${bold(c)}</td>`).join("") + "</tr>").join("") + "</table>");
  }
  return out.join("\n").replace(/\n(<table)/g, "$1").replace(/(<\/table>)\n/g, "$1");
}

let state = null;
let map = null, markers = {}, officeMarker = null, lastPins = "";
let selected = null;
let renderedMessages = 0;
let firstMessageFilled = false;

// ---------------------------------------------------------------- criteria form
const SCALARS = ["max_total_monthly", "max_commute_min", "min_beds", "move_in_by"];
let draft = null;       // the form's current values while the user edits
let dirty = false;

function criteriaToDraft(c) {
  return {
    max_total_monthly: c.max_total_monthly ?? "", max_commute_min: c.max_commute_min ?? "",
    min_beds: c.min_beds ?? "", move_in_by: c.move_in_by ?? "",
    must_haves: (c.must_haves || []).map((m) => m.feature), preferences: [...(c.preferences || [])],
  };
}

function renderCriteria() {
  const form = $("#criteria");
  if (!dirty) draft = criteriaToDraft(state.criteria || {});
  const saved = criteriaToDraft(state.criteria || {});
  for (const k of SCALARS) {
    const input = form.elements[k];
    if (document.activeElement !== input) input.value = draft[k];
    input.classList.toggle("edited", String(draft[k]) !== String(saved[k]));
  }
  form.querySelectorAll(".badge").forEach((b) => {
    const why = (state.inferred || {})[b.dataset.for];
    b.textContent = why ? "inferred: please check" : "";
    b.title = why ? `The assistant filled this in (${why}). Fix it if it's wrong.` : "";
  });
  for (const list of ["must_haves", "preferences"]) {
    const box = form.querySelector(`.chips[data-list=${list}]`);
    box.innerHTML = draft[list].map((v, i) =>
      `<span class="chip">${esc(v)}<button type="button" data-list="${list}" data-i="${i}" aria-label="Remove ${esc(v)}">×</button></span>`
    ).join("") || `<span class="hint">None</span>`;
  }
  const busy = !!state.busy || state.done;
  $("#apply").disabled = !dirty || busy;
  $("#reset").disabled = !dirty;
  if (dirty) $("#crit-status").textContent = busy ? "Changes not applied yet (wait for the assistant)" : "Changes not applied yet";
  else if ($("#crit-status").textContent.startsWith("Changes not")) $("#crit-status").textContent = "";
}

function markDirty() { dirty = true; renderCriteria(); }

$("#criteria").addEventListener("input", (e) => {
  if (SCALARS.includes(e.target.name)) { draft[e.target.name] = e.target.value; markDirty(); }
});
$("#criteria").addEventListener("keydown", (e) => {
  if (e.target.classList.contains("add") && e.key === "Enter") {
    e.preventDefault();
    const v = e.target.value.trim();
    if (v) { draft[e.target.dataset.list].push(v); e.target.value = ""; markDirty(); }
  }
});
$("#criteria").addEventListener("click", (e) => {
  const b = e.target.closest(".chip button");
  if (b) { draft[b.dataset.list].splice(Number(b.dataset.i), 1); markDirty(); }
});
$("#reset").addEventListener("click", () => { dirty = false; renderCriteria(); });
$("#criteria").addEventListener("submit", async (e) => {
  e.preventDefault();
  const saved = criteriaToDraft(state.criteria || {});
  const edits = {};
  for (const k of [...SCALARS, "must_haves", "preferences"]) {
    if (JSON.stringify(draft[k]) !== JSON.stringify(saved[k])) edits[k] = draft[k];
  }
  // A blank number box means "no limit"; send it as an empty value so the harness clears that limit.
  const r = await fetch("/api/criteria", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(edits) });
  if (r.ok) { dirty = false; $("#crit-status").textContent = "Applied. Re-checking listings…"; }
  else $("#crit-status").textContent = "Wait for the assistant to finish, then apply.";
  poll();
});

// ---------------------------------------------------------------- map
function initMap() {
  map = L.map("map", { zoomControl: true, zoomSnap: 0.25 }).setView([40.74, -73.96], 11);
  window.addEventListener("resize", () => map.invalidateSize());
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 18, attribution: "&copy; OpenStreetMap contributors",
  }).addTo(map);
}

const COLORS = { pass: "#1a7f37", unknown: "#b7791f", fail: "#8a8f98" };

function renderMap() {
  if (!map) initMap();
  const rows = state.listings || [];
  const key = JSON.stringify(rows.map((r) => [r.id, r.status, r.lat]));
  if (key === lastPins) return;
  lastPins = key;
  Object.values(markers).forEach((m) => m.remove());
  markers = {};
  if (state.office && !officeMarker) {
    officeMarker = L.marker([state.office.lat, state.office.lng], {
      icon: L.divIcon({ className: "", html: '<div style="width:14px;height:14px;background:#1f4fbf;border:2px solid #fff;border-radius:3px;box-shadow:0 0 2px #000"></div>', iconSize: [14, 14] }),
    }).addTo(map).bindTooltip(state.office.name);
  }
  const pts = state.office ? [[state.office.lat, state.office.lng]] : [];
  for (const r of rows) {
    if (r.lat == null) continue;
    const m = L.circleMarker([r.lat, r.lng], {
      radius: r.status === "pass" ? 9 : 7, color: "#fff", weight: 2, fillColor: COLORS[r.status], fillOpacity: 0.95,
    }).addTo(map);
    m.bindPopup(`<b>${esc(r.id)}</b> ${esc(r.address)}<br>${money(r.total)}/mo · ${r.commute_min ?? "?"} min` +
      (r.status === "pass" ? "" : `<br><i>${esc(r.reasons.join("; "))}</i>`));
    m.on("click", () => select(r.id, false));
    markers[r.id] = m;
    pts.push([r.lat, r.lng]);
  }
  const fit = () => { map.invalidateSize(); if (pts.length > 1) map.fitBounds(pts, { padding: [24, 24], maxZoom: 13.5 }); };
  fit();
  setTimeout(fit, 250); // once more after the layout settles, so the map knows its real size
}

function select(id, fromList) {
  selected = id;
  document.querySelectorAll("#shortlist tbody tr").forEach((tr) => tr.classList.toggle("selected", tr.dataset.id === id));
  const m = markers[id];
  if (m && fromList) { map.panTo(m.getLatLng()); m.openPopup(); }
  if (!fromList) document.querySelector(`#shortlist tr[data-id="${id}"]`)?.scrollIntoView({ block: "nearest" });
}

// ---------------------------------------------------------------- shortlist
function renderList() {
  const rows = state.listings || [];
  const pass = rows.filter((r) => r.status === "pass");
  const near = rows.filter((r) => r.status !== "pass");
  const noNotes = pass.every((r) => !r.note);
  const noMusts = !(state.criteria?.must_haves || []).length;
  document.querySelectorAll("#shortlist th:nth-child(5)").forEach((th) => (th.hidden = noMusts));
  $("#list-count").textContent = pass.length ? `${pass.length} meet every limit` : "";
  $("#empty-list").hidden = rows.length > 0;
  $("#shortlist tbody").innerHTML = pass.map((r) => {
    const feats = Object.entries(r.features || {}).map(([k, v]) =>
      `<span class="quote"><b>${esc(k)}</b><br>“${esc(v.quote)}”</span>`).join("");
    const breakdown = r.price_text.replace(/^\$[\d,]+ total /, "");
    return `<tr data-id="${esc(r.id)}" class="${r.id === selected ? "selected" : ""}">
      <td><b>${esc(r.id)}</b></td><td>${esc(r.address)}</td>
      <td class="total"><b>${money(r.total)}</b><small>${esc(breakdown)}</small>
        ${r.price_conflict ? '<span class="conflict">Sources list different prices (see above)</span>' : ""}</td>
      <td>${r.commute_min ?? "?"} min</td>${noMusts ? "" : `<td>${feats || '<span class="hint">—</span>'}</td>`}
      ${noNotes ? "" : `<td>${esc(r.note) || '<span class="hint">—</span>'}</td>`}</tr>`;
  }).join("");
  $("#near-count").textContent = near.length ? `(${near.length})` : "";
  $("#near-wrap").hidden = near.length === 0;
  // Hide the note column when the assistant gave no notes at all, rather than a column of dashes.
  document.querySelectorAll("#shortlist th:last-child").forEach((th) => (th.hidden = noNotes));
  $("#near").innerHTML = near.map((r) =>
    `<li data-id="${esc(r.id)}"><b>${esc(r.id)}</b>${esc(r.address)}: ${esc(r.reasons.join("; "))}</li>`).join("");
}
$("#shortlist tbody").addEventListener("click", (e) => { const tr = e.target.closest("tr"); if (tr) select(tr.dataset.id, true); });
$("#near").addEventListener("click", (e) => { const li = e.target.closest("li"); if (li) select(li.dataset.id, true); });

// ---------------------------------------------------------------- chat
function renderChat() {
  const box = $("#messages");
  const msgs = state.messages || [];
  for (; renderedMessages < msgs.length; renderedMessages++) {
    const m = msgs[renderedMessages];
    const div = document.createElement("div");
    div.className = `msg ${m.role}`;
    div.innerHTML = fmt(m.text);
    box.appendChild(div);
    // Show the question and the start of its answer: scroll to the latest user message.
    const anchor = m.role === "assistant" ? (div.previousElementSibling || div) : div;
    box.scrollTop = anchor.offsetTop - 8;
  }
  $("#busy").hidden = !state.busy;
  $("#busy-text").textContent = state.busy ? state.busy + "…" : "";
  $("#tools").innerHTML = (state.tools || []).map((t) => `<li>${esc(t)}</li>`).join("");
  $("#error").hidden = !state.error;
  $("#error").textContent = state.error || "";
  $("#send").disabled = !!state.busy || state.done;
  if (!firstMessageFilled && state.suggested_first_message) {
    $("#input").value = state.suggested_first_message;
    firstMessageFilled = true;
  }
  if (!state.busy && $("#crit-status").textContent.startsWith("Applied")) $("#crit-status").textContent = "";
}

$("#composer").addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = $("#input").value.trim();
  if (!text) return;
  const r = await fetch("/api/message", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text }) });
  if (r.ok) $("#input").value = "";
  poll();
});
$("#input").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); $("#composer").requestSubmit(); }
});

$("#done-btn").addEventListener("click", async () => {
  if (!confirm("Finish the task? You won't be able to send more messages.")) return;
  await fetch("/api/done", { method: "POST" });
  poll();
});

// ---------------------------------------------------------------- loop
async function poll() {
  try {
    const r = await fetch("/api/state");
    state = await r.json();
  } catch {
    if (state?.done) return; // the harness has shut the page down after Done
    return;
  }
  document.body.classList.toggle("chat-only", !state.controls);
  $("#task-text").textContent = state.task_card;
  renderChat();
  if (state.controls) { renderCriteria(); renderList(); renderMap(); }
  $("#finished").hidden = !state.done;
}

poll();
setInterval(poll, 1500);
