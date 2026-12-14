// Apartment search page. Polls /api/state and renders it; posts chat messages and criteria edits.
// The baseline gets the chat only (body.chat-only); agents with harness controls also get map, shortlist, criteria.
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

function parsePrice(priceText) {
  const raw = String(priceText || "");
  let conflict = "";
  const cMatch = raw.match(/\[prices differ:\s*([^\]]+)\]/i);
  if (cMatch) conflict = cMatch[1].trim();
  const clean = raw.replace(/\s*\[prices differ:[^\]]+\]/i, "").trim();
  const pMatch = clean.match(/\((.+)\)/);
  const inside = pMatch ? pMatch[1].trim() : clean.replace(/^\$[\d,]+\s+total\s*/i, "").trim();

  const noFees = inside.match(/^rent\s+(\$[\d,]+),\s*no fees listed$/i);
  if (noFees) return { rent: noFees[1], feeText: "No fees listed", hasFees: false, conflict };

  const withFees = inside.match(/^rent\s+(\$[\d,]+)\s*\+\s*(.+)$/i);
  if (withFees) return { rent: withFees[1], feeText: "+ " + withFees[2].trim(), hasFees: true, conflict };

  const inclFees = inside.match(/already includes\s+(.+)$/i);
  if (inclFees) return { rent: null, feeText: "Includes " + inclFees[1].trim(), hasFees: true, conflict };

  return { rent: null, feeText: inside || "See listing", hasFees: false, conflict };
}

function parseTool(line) {
  const s = String(line || "").trim();
  const parts = s.split(/\s+/);
  if (parts[0] === "listings" && parts[1] === "show") {
    return { verb: "show", cls: "show", arg: parts.slice(2).join(" ") || s };
  }
  if (parts[0] === "listings" && parts[1] === "search") {
    return { verb: "search", cls: "search", arg: parts.slice(2).join(" ") || "all" };
  }
  if (parts[0] === "commute") {
    return { verb: "commute", cls: "commute", arg: parts.slice(1).join(" ") || s };
  }
  return { verb: (parts[0] || "tool").toLowerCase(), cls: "", arg: parts.slice(1).join(" ") || s };
}

function capFirst(s) {
  const str = String(s || "").trim();
  return str ? str.charAt(0).toUpperCase() + str.slice(1) : "";
}

let state = null;
let map = null, markers = {}, officeMarker = null, lastPins = "";
let selected = null;
let renderedMessages = 0;
let firstMessageFilled = false;
let lastObservedTools = [];
let activityExpanded = false;

// Close task brief popover on outside click
document.addEventListener("click", (e) => {
  const task = $("#task");
  if (task && task.open && !task.contains(e.target)) task.open = false;
});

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
  let activeCount = 0;
  for (const k of SCALARS) {
    const input = form.elements[k];
    if (document.activeElement !== input) input.value = draft[k];
    const isEdited = String(draft[k]) !== String(saved[k]);
    input.classList.toggle("edited", isEdited);
    const box = input.closest(".field-box");
    if (box) box.classList.toggle("is-edited", isEdited);
    if (String(saved[k]).trim() !== "") activeCount++;
  }
  activeCount += (saved.must_haves || []).length;

  form.querySelectorAll(".badge").forEach((b) => {
    const why = (state.inferred || {})[b.dataset.for];
    b.textContent = why ? "inferred — check" : "";
    b.title = why ? `The assistant filled this in (${why}). Fix it if it's wrong.` : "";
  });

  for (const list of ["must_haves", "preferences"]) {
    const box = form.querySelector(`.chips[data-list=${list}]`);
    box.innerHTML = draft[list].map((v, i) =>
      `<span class="chip">${esc(v)}<button type="button" data-list="${list}" data-i="${i}" aria-label="Remove ${esc(v)}">×</button></span>`
    ).join("");
  }

  const busy = !!state.busy || state.done;
  $("#apply").disabled = !dirty || busy;
  $("#reset").disabled = !dirty;

  const status = $("#crit-status");
  if (dirty) {
    status.textContent = busy ? "Unsaved · waiting…" : "Unsaved changes";
    status.className = "crit-status warn";
  } else if (status.textContent.startsWith("Applied")) {
    status.className = "crit-status live";
  } else if (activeCount > 0) {
    status.textContent = `${activeCount} active`;
    status.className = "crit-status";
  } else {
    status.textContent = "";
    status.className = "crit-status";
  }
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
  if (r.ok) {
    dirty = false;
    $("#crit-status").textContent = "Applied · re-checking…";
    $("#crit-status").className = "crit-status live";
  } else {
    $("#crit-status").textContent = "Wait for assistant, then apply.";
    $("#crit-status").className = "crit-status warn";
  }
  poll();
});

// ---------------------------------------------------------------- map
function initMap() {
  map = L.map("map", { zoomControl: true, zoomSnap: 0.25 }).setView([40.74, -73.96], 11);
  window.addEventListener("resize", () => map.invalidateSize());
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 18, attribution: "&copy; OpenStreetMap",
  }).addTo(map);
}

const COLORS = { pass: "#059669", unknown: "#d97706", fail: "#dc2626" };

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
      icon: L.divIcon({
        className: "",
        html: '<div style="width:14px;height:14px;background:#2563eb;border:2px solid #fff;border-radius:4px;box-shadow:0 1px 4px rgba(15,23,42,.38)"></div>',
        iconSize: [14, 14],
      }),
    }).addTo(map).bindTooltip(state.office.name);
  }
  const pts = state.office ? [[state.office.lat, state.office.lng]] : [];
  for (const r of rows) {
    if (r.lat == null) continue;
    const m = L.circleMarker([r.lat, r.lng], {
      radius: r.status === "pass" ? 8.5 : 6.5,
      color: "#fff",
      weight: 2,
      fillColor: COLORS[r.status] || COLORS.fail,
      fillOpacity: r.status === "pass" ? 0.96 : 0.85,
    }).addTo(map);
    m.bindPopup(`<b>${esc(r.id)}</b> ${esc(r.address)}<br><b>${money(r.total)}/mo</b> · ${r.commute_min ?? "?"} min` +
      (r.status === "pass" ? "" : `<br><i>${esc(r.reasons.join("; "))}</i>`));
    m.on("click", () => select(r.id, false));
    markers[r.id] = m;
    pts.push([r.lat, r.lng]);
  }
  const fit = () => {
    map.invalidateSize();
    if (pts.length > 1) map.fitBounds(pts, { paddingTopLeft: [28, 34], paddingBottomRight: [28, 22], maxZoom: 13.5 });
  };
  fit();
  setTimeout(fit, 250); // once more after the layout settles, so the map knows its real size
}

function select(id, fromList) {
  selected = id;
  document.querySelectorAll(".listing-card, .near-card").forEach((el) => el.classList.toggle("selected", el.dataset.id === id));
  const m = markers[id];
  if (m && fromList) { map.panTo(m.getLatLng()); m.openPopup(); }
  if (!fromList) document.querySelector(`[data-id="${id}"]`)?.scrollIntoView({ block: "nearest", behavior: "smooth" });
}

// ---------------------------------------------------------------- shortlist & near misses
function renderList() {
  const rows = state.listings || [];
  const pass = rows.filter((r) => r.status === "pass");
  const near = rows.filter((r) => r.status !== "pass");
  const crit = state.criteria || {};

  // Calm plain-text header summary (no pill clutter)
  const stats = $("#summary-stats");
  if (rows.length) {
    const parts = [
      `<span class="stat-item"><i class="dot pass"></i><b>${pass.length}</b> verified</span>`,
    ];
    if (near.length) {
      parts.push(`<span class="stat-sep">·</span><span class="stat-item muted">${near.length} near miss${near.length === 1 ? "" : "es"}</span>`);
    }
    stats.innerHTML = parts.join("");
  } else {
    stats.innerHTML = "";
  }

  // Shortlist count + empty state
  const listCount = $("#list-count");
  listCount.hidden = pass.length === 0;
  listCount.textContent = pass.length ? `${pass.length}` : "";
  $("#empty-list").hidden = pass.length > 0;
  $("#empty-list").textContent = rows.length > 0
    ? "No checked listings meet every hard limit yet. Try adjusting a limit or ask the assistant for more."
    : state.busy
      ? "Searching and verifying listings…"
      : "No verified listings yet. Send a request to search.";

  $("#shortlist").innerHTML = pass.map((r) => {
    const p = parsePrice(r.price_text);
    const metaParts = [];

    if (p.rent) {
      if (p.hasFees) {
        metaParts.push(`<span>Rent ${esc(p.rent)} <b class="fee-inline">${esc(p.feeText)}</b></span>`);
      } else {
        metaParts.push(`<span>Rent ${esc(p.rent)}</span>`);
        metaParts.push(`<span>${esc(p.feeText)}</span>`);
      }
    } else if (p.feeText) {
      metaParts.push(`<span>${esc(p.feeText)}</span>`);
    }

    if (crit.max_total_monthly && r.total != null) {
      const diff = Number(crit.max_total_monthly) - Number(r.total);
      metaParts.push(
        `<span class="meta-ok">${diff > 0 ? `${money(diff)} under budget` : `Within ${money(crit.max_total_monthly)}`}</span>`
      );
    }
    if (crit.min_beds) metaParts.push(`<span>${esc(crit.min_beds)}+ BR</span>`);
    if (crit.move_in_by) metaParts.push(`<span>Move-in OK</span>`);

    const feats = Object.entries(r.features || {}).map(([k, v]) =>
      `<span class="quote"><b>✓ ${esc(k)}</b> “${esc(v.quote)}”</span>`
    ).join("");

    const conflictText = p.conflict || (r.price_conflict ? "Sources list different prices — verified newest source" : "");

    return `<article class="listing-card ${r.id === selected ? "selected" : ""}" data-id="${esc(r.id)}" role="listitem">
      <div class="card-primary">
        <div class="card-ident">
          <span class="listing-id">${esc(r.id)}</span>
          <span class="listing-address">${esc(r.address)}</span>
        </div>
        <div class="card-metrics">
          <span class="metric-total">${money(r.total)}<small>/mo</small></span>
          <span class="metric-sep">·</span>
          <span class="metric-commute">${r.commute_min != null ? esc(r.commute_min) + " min" : "—"}</span>
        </div>
      </div>
      <div class="card-meta">${metaParts.join('<span class="meta-dot">·</span>')}</div>
      ${conflictText ? `<div class="conflict-inline">⚠ Price conflict resolved: ${esc(conflictText)}</div>` : ""}
      ${feats ? `<div class="must-quotes">${feats}</div>` : ""}
      ${r.note ? `<p class="assistant-note">${esc(r.note)}</p>` : ""}
    </article>`;
  }).join("");

  // Near misses section (clean compact 2-line rows)
  const nearCount = $("#near-count");
  nearCount.hidden = near.length === 0;
  nearCount.textContent = near.length ? `${near.length}` : "";
  $("#empty-near").hidden = near.length > 0;

  $("#near").innerHTML = near.map((r) => {
    const p = parsePrice(r.price_text);
    const isUnknown = r.status === "unknown";
    const rentMeta = p.rent
      ? `Rent ${p.rent}${p.hasFees ? " " + p.feeText : ""}`
      : p.feeText;
    const reasonText = (r.reasons || []).map(capFirst).join(" · ") || (isUnknown ? "Unconfirmed requirement" : "Missed a hard limit");

    return `<li class="near-card ${isUnknown ? "unknown" : "fail"} ${r.id === selected ? "selected" : ""}" data-id="${esc(r.id)}">
      <div class="near-primary">
        <div class="near-ident">
          <i class="dot ${isUnknown ? "unknown" : "fail"}" aria-hidden="true"></i>
          <span class="listing-id subtle">${esc(r.id)}</span>
          <span class="near-address">${esc(r.address)}</span>
        </div>
        <div class="near-metrics">
          <span class="near-total">${money(r.total)}<small>/mo</small></span>
          <span class="metric-sep">·</span>
          <span class="near-commute">${r.commute_min != null ? esc(r.commute_min) + " min" : "—"}</span>
        </div>
      </div>
      <div class="near-sub">
        <span class="near-reason ${isUnknown ? "unknown" : "fail"}">${esc(reasonText)}</span>
        ${rentMeta ? `<span class="meta-dot">·</span><span class="near-rent">${esc(rentMeta)}</span>` : ""}
      </div>
      ${p.conflict ? `<div class="conflict-inline near-conflict">⚠ ${esc(p.conflict)}</div>` : ""}
    </li>`;
  }).join("");
}

$("#shortlist").addEventListener("click", (e) => {
  const card = e.target.closest(".listing-card");
  if (card) select(card.dataset.id, true);
});
$("#near").addEventListener("click", (e) => {
  const li = e.target.closest("li");
  if (li) select(li.dataset.id, true);
});

// ---------------------------------------------------------------- tool activity
$("#activity-toggle").addEventListener("click", () => {
  activityExpanded = !activityExpanded;
  renderActivity();
});

function renderActivity() {
  const panel = $("#activity-panel");
  const badge = $("#activity-badge");
  const toggle = $("#activity-toggle");
  const spinner = $("#busy-spinner");
  const dot = $("#activity-dot");
  const text = $("#busy-text");
  const toolsEl = $("#tools");

  const isBusy = !!state.busy;
  const liveTools = state.tools || [];
  if (liveTools.length) lastObservedTools = liveTools;

  panel.classList.toggle("is-busy", isBusy);
  spinner.hidden = !isBusy;
  dot.hidden = isBusy;

  if (isBusy) {
    badge.hidden = false;
    badge.textContent = "Live";
    badge.className = "activity-badge live";
    toggle.hidden = true;
    text.textContent = state.busy + "…";
    toolsEl.hidden = liveTools.length === 0;
    toolsEl.innerHTML = liveTools.map((t, idx) => {
      const parsed = parseTool(t);
      const isLatest = idx === liveTools.length - 1;
      return `<li class="tool-step ${isLatest ? "latest" : ""}"><span class="tool-verb ${parsed.cls}">${esc(parsed.verb)}</span><span class="tool-arg">${esc(parsed.arg)}</span></li>`;
    }).join("");
    return;
  }

  badge.hidden = true;
  const rows = state.listings || [];

  if (lastObservedTools.length) {
    dot.className = "activity-dot done";
    text.textContent = rows.length
      ? `Checked ${rows.length} listing${rows.length === 1 ? "" : "s"} via pages & transit`
      : "Last check complete";
    toggle.hidden = false;
    toggle.textContent = activityExpanded ? "Hide steps ▴" : `${lastObservedTools.length} steps ▾`;
    toggle.setAttribute("aria-expanded", String(activityExpanded));
    toolsEl.hidden = !activityExpanded;
    toolsEl.innerHTML = lastObservedTools.map((t) => {
      const parsed = parseTool(t);
      return `<li class="tool-step"><span class="tool-verb ${parsed.cls}">${esc(parsed.verb)}</span><span class="tool-arg">${esc(parsed.arg)}</span></li>`;
    }).join("");
  } else if (rows.length) {
    dot.className = "activity-dot done";
    const passCount = rows.filter((r) => r.status === "pass").length;
    const nearCount = rows.length - passCount;
    text.textContent = `Checked ${rows.length} listings (${passCount} passed, ${nearCount} near miss${nearCount === 1 ? "" : "es"}) via pages & transit`;
    toggle.hidden = false;
    toggle.textContent = activityExpanded ? "Hide IDs ▴" : "Checked IDs ▾";
    toggle.setAttribute("aria-expanded", String(activityExpanded));
    toolsEl.hidden = !activityExpanded;
    toolsEl.innerHTML = rows.slice(0, 12).map((r) =>
      `<li class="tool-step"><span class="tool-verb ${r.status === "pass" ? "pass" : "checked"}">${r.status === "pass" ? "pass" : "checked"}</span><span class="tool-arg">${esc(r.id)}</span></li>`
    ).join("") + (rows.length > 12 ? `<li class="tool-step"><span class="tool-arg">+${rows.length - 12} more</span></li>` : "");
  } else {
    dot.className = "activity-dot idle";
    text.textContent = "Ready — live checks appear here while searching.";
    toggle.hidden = true;
    toolsEl.hidden = true;
    toolsEl.innerHTML = "";
  }
}

// ---------------------------------------------------------------- chat
function renderChat() {
  const box = $("#messages");
  const msgs = state.messages || [];

  for (; renderedMessages < msgs.length; renderedMessages++) {
    const m = msgs[renderedMessages];
    const div = document.createElement("div");
    const isShortlistAck = m.role === "assistant" && String(m.text || "").trim() === "(updated the shortlist)";
    div.className = `msg ${m.role}${isShortlistAck ? " shortlist-ack" : ""}`;
    if (m.role === "panel") {
      div.innerHTML = fmt(m.text);
    } else if (isShortlistAck) {
      div.innerHTML = `✓ Updated the verified shortlist`;
    } else if (m.role === "user") {
      div.innerHTML = fmt(m.text);
    } else {
      div.innerHTML = `<span class="msg-role">Assistant</span><div class="msg-body">${fmt(m.text)}</div>`;
    }
    box.appendChild(div);
    // Keep latest message visible after layout settles; for a long assistant message, anchor to its preceding user prompt.
    const longAssistant = m.role === "assistant" && !isShortlistAck;
    requestAnimationFrame(() => {
      if (longAssistant && div.offsetHeight > box.clientHeight * 0.6) {
        const anchor = div.previousElementSibling || div;
        box.scrollTop = Math.max(0, anchor.offsetTop - 12);
      } else {
        box.scrollTop = box.scrollHeight;
      }
    });
  }

  renderActivity();

  $("#error").hidden = !state.error;
  $("#error").textContent = state.error || "";
  $("#send").disabled = !!state.busy || state.done;
  if (!firstMessageFilled && state.suggested_first_message) {
    $("#input").value = state.suggested_first_message;
    firstMessageFilled = true;
  }
  if (!state.busy && $("#crit-status").textContent.startsWith("Applied")) {
    $("#crit-status").textContent = "";
  }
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
  if (state?.public) {  // hosted demo: no survey; start a fresh session instead
    if (!confirm("Start over? This clears the chat and the shortlist.")) return;
    const r = await fetch("/api/reset", { method: "POST" });
    if (!r.ok) { alert("The assistant is still working. Try again when it has replied."); return; }
    firstMessageFilled = false;
    $("#input").value = "";
    poll();
    return;
  }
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
  $("#done-btn").textContent = state.public ? "Start over" : "I'm done";
  renderChat();
  if (state.controls) { renderCriteria(); renderList(); renderMap(); }
  $("#finished").hidden = !state.done;
}

poll();
setInterval(poll, 1500);
