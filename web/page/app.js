// The robot's website. One page; the part after # says which view: home, grip, how (how grip works), old (the old
// project's 81 things), a kind of thing or one size of it (grip-… or old-…), stability, you. Everything shown comes
// from /api/status, asked for afresh on every view.

const view = document.getElementById("view");
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const LEVEL = { clean: "Clean", moves: "Moved on the table", rough: "Done, untidily", lifted: "Lifted", fails: "Fails", untried: "Not tried yet", later: "For another grip" };
const cap = s => String(s).charAt(0).toUpperCase() + String(s).slice(1);
const mark = (level, title = "") => `<span class="mark ${level}" title="${esc(title)}"></span>`;
const date = s => new Date(s + "T12:00:00").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });

function counts(levels) {
  return `<div class="counts">${levels.map(l => `<span>${mark(l.key)} ${l.count} ${esc(l.name.toLowerCase())}</span>`).join("")}</div>`;
}

function bar(levels) {
  return `<div class="bar" role="img" aria-label="${esc(levels.map(l => l.count + " " + l.name).join(", "))}">
    ${levels.map(l => `<span class="${l.key}" style="flex:${l.count}"></span>`).join("")}</div>${counts(levels)}`;
}

function home(s) {
  const g = s.grip, q = s.questions.length;
  return `
    <div class="two">
      <a class="card" href="#grip"><h2>Grip</h2>${bar(g.levels)}<p>${esc(g.problem)}</p></a>
      <a class="card" href="#log"><h2>Timeline</h2><p>What was done, when, and how long each step took.</p></a>
    </div>
    <div class="two">
      <a class="card" href="#how"><h2>How grip works</h2><p>One function, three orders: take, hold, put down.</p></a>
      <a class="card" href="#stability"><h2>Stability</h2><p>${esc(s.stability.state)}</p></a>
    </div>
    ${s.rough && s.rough.rows.length ? `<a class="card" href="#rough"><h2>In a rough world</h2><p>${esc(s.rough.short || "The function with the wrist, the motors and the senses a little wrong.")}</p></a>` : ""}
    ${q ? `<a class="card" href="#you"><h2>${q} question${q > 1 ? "s" : ""} for you</h2><ul class="plain small">${s.questions.map(x => `<li>${esc(x.ask)}</li>`).join("")}</ul></a>` : ""}`;
}

// The grid of one set of things: a table per shape, a row per kind, a column per size, a mark per thing.
function tables(g) {
  const row = r => `
    <tr class="${r.things ? "" : "none"}">
      <th scope="row"><span>${esc(cap(r.label))}</span>
        <span class="means">${r.things ? esc(cap(r.like.join(", "))) + (r.things > r.like.length ? " …" : "") : "Nothing of this kind yet"}</span></th>
      ${r.cells.map(c => c.things.length
        ? `<td><a class="cell" href="#${c.id}" aria-label="${esc(c.size + ": " + c.summary)}">${c.things.map(t => mark(t.level, t.name + ": " + LEVEL[t.level])).join("")}</a></td>`
        : `<td class="blank">·</td>`).join("")}
    </tr>`;
  return `
    ${g.shapes.map(sh => `
    <section class="shape">
      <header><h2>${esc(sh.name)}</h2></header>
      <div class="tablewrap"><table class="kinds">
        <thead><tr><th></th>${g.sizes.map(z => `<th scope="col">${esc(z.word)}<span class="means">${esc(z.means)}</span></th>`).join("")}</tr></thead>
        <tbody>${sh.rows.map(row).join("")}</tbody>
      </table></div>
    </section>`).join("")}`;
}

function legend(g) {
  return `<div class="legend small">${g.levels.map(l => `<div>${mark(l.key)}<span><b>${l.count} ${esc(l.name.toLowerCase())}.</b> ${esc(l.means)}</span></div>`).join("")}</div>`;
}

// The ways of gripping there are (the owner, 2026-12-02: "bläddra mellan nya och den gamla"): one page each, the same
// grid, and a switch between them at the top.
const flip = (s, key) => `<nav class="flip" aria-label="Which way of gripping">${s.ways.map(w =>
  `<a href="#${w.page}" class="${w.key === key ? "on" : ""}" title="${esc(w.what)}">${esc(w.name)}</a>`).join("")}</nav>`;

function between(b) {
  if (!b.things) return "";
  const tried = b.levels.some(l => l.key !== "untried");
  return `<section class="stack"><h2>Things in between</h2>
    <p class="small muted">${b.things} things that lie between those above in size and weight. Nothing was made for them, and the network has never been shown one.${tried && b.checked ? ` Tried ${date(b.checked)}.` : ""}</p>
    ${legend(b)}${tables(b)}</section>`;
}

// The network grown size by size, taught only by watching (sim/grow.py): three small drawings on one scale of sizes,
// each from zero, the tries it was taught and the tries kept out.
function grown(g) {
  const size = s => `${s.layers.length}×${s.layers[0]}`;
  const W = 250, H = 132, L = 34, R = 8, T = 10, B = 22, n = g.length;
  const x = i => L + (W - L - R) * i / (n - 1);
  const draw = (k, title, unit, digits) => {
    const top = Math.max(...g.map(s => Math.max(s.taught[k], s.kept_out[k]))) * 1.08;
    const y = v => T + (H - T - B) * (1 - v / top);
    const line = key => g.map((s, i) => `${i ? "L" : "M"}${x(i).toFixed(1)} ${y(s[key][k]).toFixed(1)}`).join(" ");
    const dots = (key, word) => g.map((s, i) => `<circle class="${key}" cx="${x(i).toFixed(1)}" cy="${y(s[key][k]).toFixed(1)}" r="3"><title>${size(s)}, ${word}: ${s[key][k].toFixed(digits)} ${unit}</title></circle>`).join("");
    const half = top / 1.08 / 2;
    return `<figure><figcaption>${title}</figcaption>
      <svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${title}: ${g.map(s => `${size(s)} ${s.taught[k].toFixed(digits)}`).join(", ")}">
        ${[0, half, 2 * half].map(v => `<line class="grid" x1="${L}" x2="${W - R}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}"/><text class="tick" x="${L - 5}" y="${(y(v) + 3.5).toFixed(1)}" text-anchor="end">${v ? v.toFixed(digits) : "0"}</text>`).join("")}
        ${g.map((s, i) => `<text class="tick" x="${x(i).toFixed(1)}" y="${H - 6}" text-anchor="middle">${i + 1}</text>`).join("")}
        <path class="kept_out" d="${line("kept_out")}"/><path class="taught" d="${line("taught")}"/>
        ${dots("kept_out", "tries kept out")}${dots("taught", "tries taught")}
      </svg></figure>`;
  };
  const tried = g.map((s, i) => s.in_charge ? `${s.in_charge.tries_ok} of ${s.in_charge.tries} at size ${i + 1}` : "").filter(Boolean);
  return `<div class="stack grown"><h3>Grown, size by size</h3>
    <p class="small muted">Taught only by watching the function, begun small and made bigger each time it stopped getting better. How far its answer is from the function's at a typical moment: lower is closer.</p>
    <p class="small grown-key"><span><i class="taught"></i>the tries it was taught</span><span><i class="kept_out"></i>the tries kept out</span></p>
    <div class="grown-row">${draw(0, "The strings, hundredths of their travel", "hundredths", 2)}${draw(1, "The thumb and the spread, degrees", "degrees", 2)}${draw(2, "The wrist's step, mm a tick", "mm", 3)}</div>
    <p class="small muted">Sizes 1 to ${n}, layers × numbers in each: ${g.map(size).join(", ")}.${tried.length ? ` In the function's place, tries passed: ${tried.join(", ")}.` : ""}</p></div>`;
}

function net(s) {
  const g = s.by.network.designed, n = s.how.net;
  const kept = n && n.turns.length ? n.turns.reduce((a, x) => x.tries_ok >= a.tries_ok ? x : a) : null;      // the turn whose network is the one shown: the best, not the last
  const taught = n ? `Taught on ${n.examples.toLocaleString("en")} moments of ${n.things} things${kept ? `, ${kept.turn} turn${kept.turn > 1 ? "s" : ""} with itself in charge` : ""}.${kept && n.turns.length > kept.turn ? " A later turn made it worse and is not shown." : ""}` : "Not trained on this computer yet.";
  return `
    <h1>Grip</h1>
    ${flip(s, "network")}
    <p>The neural network in the function's place. It has no plan and no rules: the function taught it. ${taught}</p>
    ${legend(g)}
    <p class="small muted">One mark is one thing; click it to see its film: of its first try that fails, or of one that passes. The same 14 tries as for the function. Two of each thing's tries were kept out of the teaching.${g.checked ? ` Tried ${date(g.checked)}.` : ""}</p>
    ${tables(g)}
    ${between(s.by.network.between)}
    <p class="small"><a href="#inside-network">How it is built: every value that goes in and comes out</a> · <a href="#how">How grip works, and the network</a></p>`;
}

function mover(s) {
  const g = s.by.mover.designed, m = s.how.mover;
  const taught = m ? `Taught on ${m.moments.toLocaleString("en")} moments of the function's own tries; on a try it was never shown, its strings are off by ${m.strings[1]} of their travel and the wrist by ${m.wrist[1]} mm a tick.` : "Not trained on this computer yet.";
  return `
    <h1>Grip</h1>
    ${flip(s, "mover")}
    <p>The function still decides every step, makes the plan and writes down what it finds. A network moves the hand from that, and writes nothing. ${taught}</p>
    ${legend(g)}
    <p class="small muted">One mark is one thing; click it to see its film: of its first try that fails, or of one that passes. The same 14 tries as for the function. Two of each thing's tries were kept out of the teaching.${g.checked ? ` Tried ${date(g.checked)}.` : ""}</p>
    ${tables(g)}
    ${between(s.by.mover.between)}
    <p class="small"><a href="#inside-mover">How it is built: every value that goes in and comes out</a></p>`;
}

function grip(s) {
  const g = s.grip;
  return `
    <h1>Grip</h1>
    ${flip(s, "grip")}
    <p>${esc(g.problem)}</p>
    <p class="muted">Next: ${esc(g.next)}</p>
    ${legend(g)}
    <p class="small muted">One mark is one thing; click it to see its film. Each thing is tried 14 times: seen exactly where it is and 5 mm off in six directions, set down in two places. Nothing is random: the same try always goes the same way.${g.checked ? ` Tried ${date(g.checked)}.` : ""}</p>
    ${tables(g)}
    ${between(s.by.grip.between)}
    <p class="small"><a href="#inside-grip">How it is built: every value that goes in and comes out</a> · <a href="#how">How grip works</a> · <a href="#old">The old 81 things</a></p>
    <div class="two">
      <div class="stack"><h3>Not shown here</h3><ul class="plain small">${g.not_shown.map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>
      <div class="stack"><h3>What the simulation leaves out</h3><ul class="plain small">${g.sim_misses.map(x => `<li>${esc(x)}</li>`).join("")}</ul></div>
    </div>`;
}

function old(s) {
  const g = s.old;
  if (g.missing) return `<h1>The old 81 things</h1><p class="error">${esc(g.missing)}</p>`;
  return `
    <div class="stack"><a class="back" href="#grip">← Grip</a><h1>The old 81 things</h1>
      <p>How the old project's grips did, each thing with its own numbers found by a search.</p></div>
    <div class="card stack">
      <p class="small muted">${g.things} things, with ${esc(g.hand)}. Each tried 14 times: the hand placed exactly and 5 mm off each way, set down in two places. Checked ${date(g.checked)}.</p>
      ${legend(g)}
    </div>
    <p class="note"><b>The films are older than the numbers</b> (filmed ${esc(g.films_from)}). A film may show a thing rolling away where the words beside it say it stays.</p>
    ${tables(g)}`;
}

// A thing whose every try was filmed: its 14 marks are buttons, and the film, the words under it and its story are
// those of the try that is picked (the owner, 2026-11-30: "the film of every try"). TRIES: thing → its tries.
const TRIES = {};
const film = (src, says) => `<video src="${esc(src)}" controls muted loop playsinline preload="metadata"></video>
  ${says ? `<p class="small muted">${esc(says)}</p>` : ""}`;
const story = (events, forces, open) => events ? `<details class="story"${open ? " open" : ""}><summary>What happened in the film, read from the forces</summary>
  <ol class="plain small">${events.map(e => `<li>${esc(e)}</li>`).join("")}</ol>
  ${forces ? `<img src="${esc(forces)}" alt="Every press on the thing as an arrow, at the moments that matter" loading="lazy">` : ""}</details>` : "";
document.addEventListener("click", e => {
  const b = e.target.closest && e.target.closest("button.try");
  if (!b) return;
  const card = b.closest(".thing"), x = TRIES[card.dataset.thing][+b.dataset.n];
  card.querySelectorAll(".try").forEach(y => y.classList.toggle("on", y === b));
  const was = card.querySelector("details.story");
  card.querySelector(".films").innerHTML = film(x.film, x.says + ".");
  card.querySelector(".storyof").innerHTML = story(x.story, x.forces, was && was.open);
  card.querySelector("video").play().catch(() => {});
});

function group(s, id) {
  // which set of things the id is in: the old 81, or one way of gripping's designed things or those in between
  const sets = [[s.old, "old"], ...s.ways.flatMap(w => [[s.by[w.key].designed, w.page], [s.by[w.key].between, w.page]])];
  const has = g => (g.shapes || []).some(sh => sh.rows.some(r => r.id === id || r.cells.some(c => c.id === id)));
  const [set, home] = sets.find(([g]) => has(g)) || [s.grip, "grip"];
  const thing = t => {
    const each = t.tries && t.tries.rows.some(x => x.film), n = each ? t.tries.shown ?? 0 : -1;
    if (each) TRIES[t.name] = t.tries.rows;
    const tryMark = (x, i) => each && x.film
      ? `<button class="try ${x.ok ? "ok" : x.did ? "rough" : x.lifted ? "lifted" : "no"} ${i === n ? "on" : ""}" data-n="${i}" title="${esc(x.says)}" aria-label="Try ${i + 1}: ${esc(x.says)}"></button>`
      : `<span class="try ${x.ok ? "ok" : x.did ? "rough" : x.lifted ? "lifted" : "no"}" title="${esc(x.says)}"></span>`;
    return `
    <div class="card thing ${t.film ? "" : "nofilm"}" data-thing="${esc(t.name)}">
      ${t.film ? `<div class="films">${each ? film(t.tries.rows[n].film, t.tries.rows[n].says + ".") : film(t.film, t.film_says)}
        ${t.works && !each ? film(t.works.film, t.works.says) : ""}</div>` : ""}
      <div class="stack">
        <h3>${esc(cap(t.name))} <span class="muted">${esc(t.measured)}, ${t.weight_g} g</span></h3>
        <span class="level ${t.level}">${mark(t.level)} ${LEVEL[t.level]}</span>
        ${t.level === "untried" ? "" : `<p>${esc(t.says)}</p>`}
        <p class="small muted">${esc(t.how)}.</p>
        ${t.tries ? `<div class="tries ${each ? "pick" : ""}" aria-label="The 14 tries">${t.tries.rows.map(tryMark).join("")}</div>
          ${each ? `<p class="small muted">Click a try to see its film.</p>` : ""}
          ${t.tries.says ? `<p class="small muted">${esc(t.tries.says)}</p>` : ""}` : ""}
        ${t.picture ? `<div class="strip"><img src="${esc(t.picture)}" alt="Moments of the grip: ${esc(t.name)}" loading="lazy"></div>` : ""}
        ${(t.beside || []).map(b => `<figure class="beside"><div class="strip"><img src="${esc(b.picture)}" alt="${esc(cap(t.name))} beside the hand: ${esc(b.says)}" loading="lazy"></div>
          <figcaption class="small muted">${esc(b.says)}</figcaption></figure>`).join("")}
        <div class="storyof">${each ? story(t.tries.rows[n].story, t.tries.rows[n].forces) : story(t.story, t.forces)}</div>
      </div>
    </div>`;
  };
  for (const sh of set.shapes || []) for (const r of sh.rows) {
    const one = r.cells.find(c => c.id === id);
    if (r.id !== id && !one) continue;
    const cells = (one ? [one] : r.cells).filter(c => c.things.length);
    return `
      <div class="stack"><a class="back" href="#${home}">← ${home === "old" ? "The old 81 things" : "Grip: " + s.ways.find(w => w.page === home).name.toLowerCase()}</a>
        <h1>${esc(sh.name)}: ${esc(r.label)}${one ? ", " + esc(one.size) : ""}</h1></div>
      ${home === "old" ? `<p class="note"><b>The films are older than the numbers</b> (filmed ${esc(set.films_from)}). A film may show a thing rolling away where the words beside it say it stays.</p>` : ""}
      ${cells.map(c => `${one ? "" : `<h2>${esc(cap(c.size))} <span class="muted small">${esc(c.summary)}</span></h2>`}${c.things.map(thing).join("")}`).join("")}`;
  }
  return `<h1>No such group</h1><p><a href="#grip">Back to Grip</a></p>`;
}

function how(s) {
  const h = s.how;
  const list = (rows, key = "what") => `<dl class="terms">${rows.map(x => `<div><dt>${esc(x[key])}</dt>${x.means ? `<dd>${esc(x.means)}</dd>` : ""}</div>`).join("")}</dl>`;
  return `
    <div class="stack"><a class="back" href="#grip">← Grip</a><h1>How grip works</h1>
      <p>${esc(h.idea)}</p></div>
    <p class="note">${esc(h.built)}</p>
    <section class="stack"><h2>Three orders</h2>
      <p class="small muted">Something outside gives the order. Grip says when it is done.</p>
      <div class="orders">${h.order.map((o, i) => `
        <div class="card stack"><span class="label">Order ${i + 1}</span><h3>${esc(o.name)}</h3>
          <dl class="terms tight">
            <div><dt>Starts when</dt><dd>${esc(o.starts)}</dd></div>
            <div><dt>Grip</dt><dd>${esc(o.does)}</dd></div>
            <div><dt>The hand's place</dt><dd>${esc(o.hand)}</dd></div>
            <div><dt>Done when</dt><dd>${esc(o.done)}</dd></div>
          </dl></div>`).join("")}</div>
    </section>
    <div class="two">
      <section class="card stack"><h2>Decided before a run</h2><p class="small muted">The set-up, like the table. Grip chooses none of it.</p>${list(h.given)}</section>
      <section class="card stack"><h2>Not grip's job</h2>${list(h.not_grip)}</section>
    </div>
    <div class="two">
      <section class="card stack"><h2>What goes in</h2><p class="small muted">Every time it is asked.</p>${list(h.input)}</section>
      <section class="card stack"><h2>What comes out</h2><p class="small muted">Every time.</p>${list(h.output)}</section>
    </div>
    ${(h.rule || []).length ? `<section class="stack"><h2>Rules on measurements</h2>
      <p class="small muted">What the hand does differently for a kind of thing, decided from the thing's numbers. Never a rule for one named thing.</p>
      <div class="orders">${h.rule.map(r => `
        <div class="card stack"><h3>${esc(r.kind)}</h3>
          <dl class="terms tight">
            <div><dt>The hand</dt><dd>${esc(r.does)}</dd></div>
            <div><dt>Why</dt><dd>${esc(r.why)}</dd></div>
            <div><dt>Where it stands</dt><dd>${esc(r.state)}</dd></div>
          </dl></div>`).join("")}</div>
    </section>` : ""}
    ${(h.network || []).length ? `<section class="card stack"><h2>The network that is to copy it</h2>
      <p class="small"><a href="#inside-twin">How each is built: every value that goes in and comes out</a></p>
      ${h.net ? `<p class="small muted">Taught on ${h.net.examples.toLocaleString("en")} moments of ${h.net.things} things. ${h.net.tried ? `In grip's place: ${h.net.every_try} of ${h.net.tried} things pass every try, ${h.net.tries_ok} of ${h.net.tries} tries${h.net.turns.length ? `. Turn by turn of teaching: ${h.net.turns.map(x => x.tries_ok).join(", ")} tries; the best turn's network is the one kept` : ""}.` : "Not yet tried in grip's place."}</p>` : `<p class="small muted">Not trained on this computer yet.</p>`}
      ${h.net && h.net.grown ? grown(h.net.grown) : ""}
      ${list(h.network)}</section>` : ""}
    <section class="card stack"><h2>Not yet</h2><p class="small muted">What the first version does not do.</p>${list(h.not_yet)}</section>
    <section class="stack"><h2>The road</h2>
      <ol class="plain">${h.road.map(x => `<li>${esc(x.step)} <span class="muted small">${esc(x.note)}</span></li>`).join("")}</ol>
    </section>`;
}

// How each way of gripping is built (the owner, 2026-12-03: "exakt, värde för värde, indelat i kategorier och
// underkategorier"): what goes in, what comes out, of what kind, how big; web/inside.py lists it.
const KINDS = [["n", "A number", "It can be anything in a range."], ["yn", "Yes or no", ""], ["pick", "One of a few", "A word, or one of two or three whole values."],
  ["clock", "A count of ticks", ""], ["there", "Whether an entry is there", "Entries of the notebook come and go."]];
const total = c => Object.values(c).reduce((a, b) => a + b, 0);
const kinds = c => KINDS.filter(([k]) => c[k]).map(([k, name]) => `${c[k]} ${k === "n" ? (c[k] === 1 ? "number" : "numbers") : name.toLowerCase()}`).join(", ");

function side(title, groups, count) {
  const most = Math.max(...groups.map(g => total(g.count)));
  return `<div class="side"><h3>${title} <span class="muted">${total(count).toLocaleString("en")} values</span></h3>
    <p class="small muted of">${esc(kinds(count))}.</p>
    ${groups.map(g => `<div class="blk" title="${esc(kinds(g.count))}"><span>${esc(g.name)}</span><b>${total(g.count)}</b>
      <i class="strip" style="width:${Math.max(3, 100 * total(g.count) / most)}%">${KINDS.filter(([k]) => g.count[k]).map(([k]) => `<u class="k-${k}" style="flex:${g.count[k]}"></u>`).join("")}</i></div>`).join("")}</div>`;
}

function every(groups) {
  return groups.map(g => `<details class="grp"><summary><b>${esc(g.name)}</b> <span class="muted">${total(g.count || {}) || g.values.length}${g.means ? " · " + esc(g.means) : ""}</span></summary>
    ${g.missing ? `<p class="small muted">Not laid out on this computer yet.</p>` : ""}
    ${g.values.length ? `<ul class="vals">${g.values.map(x => `<li><i class="k k-${x.kind}"></i><span>${esc(x.name)}${x.of ? ` <em>${x.of.map(esc).join(" · ")}</em>` : ""}</span></li>`).join("")}</ul>` : ""}
    ${g.sub.length ? every(g.sub.map(x => ({ ...x, count: x.count || countOf(x) }))) : ""}</details>`).join("");
}
function countOf(g) {
  const c = {};
  g.values.forEach(x => { c[x.kind] = (c[x.kind] || 0) + (x.places || 1); });
  g.sub.forEach(x => Object.entries(countOf(x)).forEach(([k, n]) => { c[k] = (c[k] || 0) + n; }));
  return c;
}

// Everything in the notebook that is not an ordinary number, in the open: each choice and the answers it may have.
function chosen(c) {
  const list = k => `<ul class="vals${k.values.some(x => x.of) ? " ans" : ""}">${k.values.map(x => `<li><i class="k k-${x.kind}"></i><span>${esc(x.name)}${x.of ? ` <em>${x.of.map(esc).join(" · ")}</em>` : ""}</span></li>`).join("")}</ul>`;
  return `<section class="card stack"><h2>What in the notebook is not an ordinary number <span class="muted">${c.count}</span></h2><p class="small muted">${esc(c.says)}</p>
    ${c.kinds.map(k => `<details class="grp"${k.shut ? "" : " open"}><summary><b>${esc(k.name)}</b> <span class="muted">${k.values.length}${k.means ? " · " + esc(k.means) : ""}</span></summary>${list(k)}</details>`).join("")}</section>`;
}

function layers(z) {
  if (!z) return `<div class="mid"><p class="small muted">Not trained on this computer yet.</p></div>`;
  const most = Math.max(...z.layers);
  return `<div class="mid" role="img" aria-label="Layers of ${z.layers.join(", ")} numbers">
    <div class="layers">${z.layers.map((n, i) => `<div><i style="height:${Math.max(8, 110 * n / most)}px" class="${i === 0 || i === z.layers.length - 1 ? "edge" : ""}"></i><b>${n}</b></div>`).join("")}</div>
    <p class="small muted">${z.layers.length - 2} layers of ${z.layers[1]} between what goes in and what comes out. ${z.weights.toLocaleString("en")} numbers set by the teaching.</p></div>`;
}

// The function as a machine (the owner, 2026-12-04: "what changes tick by tick in a box; what is an event, mapped
// out"). A box is a step: what is in it is done afresh every tick. An arrow is a decision that ends the step, its
// colour what makes it. ↺ is a turn a step may take and come back from; a dashed box a step some ways skip.
const ENDS = { clock: "a clock", feel: "feel", order: "an order from outside", sim: "the simulation", once: "at once" };
function chain(steps, then) {
  return steps.map((x, i) => `<div class="sm-box${x.only ? " only" : ""}"><b>${esc(x.name)}</b>
      ${x.only ? `<span class="small muted">Only ${esc(x.only)}</span>` : ""}<span class="small">${esc(x.tick)}</span>
      ${x.loop ? `<div class="sm-loop e-${x.loop.by}"><span class="small"><b>↺ If ${esc(x.loop.when)}:</b> ${esc(x.loop.does)}</span></div>` : ""}</div>
    ${x.ends ? `<div class="sm-arrow e-${x.by}"><i></i><span class="small">${esc(cap(x.ends))}</span></div>
      ${i === steps.length - 1 && then ? `<span class="sm-to small">${esc(then)}</span>` : ""}` : ""}`).join("");
}
function flowOf(f) {
  const kinds = ["feel", "clock", "order", "sim"];
  return `<section class="stack"><h2>Its steps</h2>
    <div class="kinds-key small"><span><i class="key-box"></i>done afresh every tick</span>
      ${kinds.map(k => `<span class="e-${k}"><i class="key-arrow"></i>decided by ${ENDS[k]}</span>`).join("")}</div>
    <div class="lanes">${f.orders.map((o, i) => `<div class="lane"><div class="lane-head"><b>${esc(o.order)}</b><span class="small muted">${esc(o.starts)}</span></div>
      ${chain(o.steps, f.orders[i + 1] ? "On to " + f.orders[i + 1].order.toLowerCase() : "")}</div>`).join("")}</div>
  </section>
  <section class="stack" id="closings"><h2>The four closings</h2>
    <div class="lanes four">${f.closings.map(c => `<div class="lane"><div class="lane-head"><b>${esc(c.name)}</b>
        <span class="small muted">${esc(c.for)}${c.things ? ` ${c.things} of the 44 things.` : ""}</span></div>
      ${chain(c.steps, "Back to the function: has it")}
      <div class="lane-part small">Letting go</div>${chain(c.letting)}</div>`).join("")}</div>
  </section>`;
}

// What the notebook holds, sorted by how each entry changes (the owner, 2026-12-04: "what does the notebook consist
// of? I have to understand it"). A bar of all its numbers, a segment a kind; under it each kind's entries in plain
// words. Left of the line what needs no memory (handed in, or its own last answer), right of it what does.
function holdsOf(h) {
  const total = h.kinds.reduce((a, k) => a + k.numbers, 0), sum = f => h.kinds.filter(f).reduce((a, k) => a + k.numbers, 0);
  const free = sum(k => !k.memory), kept = sum(k => k.memory);
  const amount = k => `${k.numbers} number${k.numbers === 1 ? "" : "s"}${k.words ? ` and ${k.words} word${k.words === 1 ? "" : "s"}` : ""}`;
  const row = r => `<li><b>${r.n || ""}</b><span>${esc(cap(r.name))}${r.words ? ` <em>a word, one of ${r.words}</em>` : ""}${r.only.length ? ` <em>only ${esc(r.only.join(", "))}</em>` : ""}</span></li>`;
  const list = rows => rows.length ? `<ul class="hold-rows small">${rows.map(row).join("")}</ul>` : "";
  const card = k => {
    const plan = k.rows.filter(r => r.plan), rest = k.rows.filter(r => !r.plan);
    const body = k.key === "start"
      ? `<div class="lane-part small">The plan</div>${list(plan)}
         <details class="all"><summary class="small">The closing's own numbers for this thing: ${rest.reduce((a, r) => a + r.n, 0)}</summary>${list(rest)}</details>`
      : list(k.rows);
    return `<div class="hold-card h-${k.key}"><div class="hold-head"><i class="hk"></i><b>${esc(k.name)}</b><span class="small muted">${amount(k)}</span></div>
      ${k.means ? `<p class="small muted">${esc(k.means)}</p>` : ""}${body}</div>`;
  };
  const says = `Of its ${total} numbers ${free} need no memory and ${kept} do.`;
  return `<section class="stack" id="holds"><h2>What its notebook holds</h2>
    <div class="hold-bar" role="img" aria-label="${esc(says)}">
      <p><b>${kept}</b> of its ${total} numbers are memory. The other ${free} are handed in or are its own last answer.</p>
      <div class="hold-sides"><span style="flex:${free}"></span><span style="flex:${kept}"></span></div>
      <div class="hold-segs">${h.kinds.map(k => `<i class="h-${k.key}" style="flex:${k.numbers}" title="${esc(k.name)}: ${k.numbers}"></i>`).join("")}</div>
    </div>
    <p class="small muted">Read off the function's ${h.tries} recorded tries. One try holds only its own closing's part: ${h.per.map(p => `${esc(p.name)} ${p.numbers}`).join(", ")} numbers.</p>
    <div class="hold-cols"><div class="stack"><h3>No memory needed</h3>${h.kinds.filter(k => !k.memory).map(card).join("")}</div>
      <div class="stack"><h3>Memory</h3>${h.kinds.filter(k => k.memory).map(card).join("")}</div></div>
  </section>`;
}

// One tick of a machine, drawn: where what it is asked comes from, what it goes through, where its answer goes, and
// what comes back the next tick (the owner, 2026-12-03: "a diagram with lines"). Tall and narrow, so that it reads on a phone.
function wiring(w) {
  const wrap = (t, n) => t.split(" ").reduce((a, x) => { if ((a[a.length - 1] + " " + x).trim().length > n) a.push(x); else a[a.length - 1] = (a[a.length - 1] + " " + x).trim(); return a; }, [""]);
  const per = bw => Math.floor((bw - 18) / 5.9), tall = (bw, ...bs) => 30 + 13 * Math.max(...bs.map(b => wrap(b.says, per(bw)).length));   // (a box is as tall as its words)
  const box = (x, y, bw, h, b, cls = "") => `<rect class="wbox ${cls}" x="${x}" y="${y}" width="${bw}" height="${h}" rx="8"/>
    <text class="wt" x="${x + 10}" y="${y + 19}">${esc(b.name)}</text>
    ${wrap(b.says, per(bw)).map((l, i) => `<text class="ws" x="${x + 10}" y="${y + 34 + 13 * i}">${esc(l)}</text>`).join("")}`;
  const line = (d, cls = "") => `<path class="wl ${cls}" d="${d}" marker-end="url(#whead)"/>`;
  const SX = [34, 147, 260], SW = 106, SY = 16, SH = tall(SW, ...w.sources), BUS = SY + SH + 16, LX = 60, LW = 280, TH = tall(LW, ...w.stages, ...(w.between ? [w.between] : []));
  let o = "", y = BUS + 24;
  w.sources.forEach((b, i) => { o += box(SX[i], SY, SW, SH, b) + `<path class="wl" d="M${SX[i] + SW / 2} ${SY + SH}V${BUS}"/>`; });
  o += `<path class="wl" d="M${w.again ? 24 : SX[0] + SW / 2} ${BUS}H${SX[2] + SW / 2}"/>` + line(`M200 ${BUS}V${y - 2}`) + `<text class="ws" x="208" y="${BUS + 15}">${esc(w.into)}</text>`;
  let pill = null;
  w.stages.forEach((b, i) => {
    o += box(LX, y, LW, TH, b, "net");
    if (i > 0 && w.again) o += line(`M24 ${BUS}V${y + TH / 2}H${LX - 2}`) + `<text class="ws" transform="translate(40 ${(BUS + y + TH / 2) / 2}) rotate(-90)" text-anchor="middle">${esc(w.again)}</text>`;
    y += TH;
    if (i < w.stages.length - 1 && w.between) {
      o += line(`M200 ${y}V${y + 20}`) + box(LX, y + 22, LW, TH, w.between, "said");
      pill = y + 22 + TH / 2;
      o += line(`M200 ${y + 22 + TH}V${y + 22 + TH + 20}`);
      y += 22 + TH + 22;
    }
  });
  const L = [36, 148], R = [216, 148], lc = L[0] + L[1] / 2, rc = R[0] + R[1] / 2;
  const OY = y + 36, OH = tall(L[1], w.hand, w.keep), RY = OY + OH + 24, RH = tall(L[1], w.moves, ...(w.kept ? [w.kept] : []));
  o += `<path class="wl" d="M200 ${y}V${y + 16}"/>` + line(`M200 ${y + 16}H${lc}V${OY - 2}`) + line(`M200 ${y + 16}H${rc}V${OY - 2}`);
  o += box(L[0], OY, L[1], OH, w.hand) + box(R[0], OY, R[1], OH, w.keep) + line(`M${lc} ${OY + OH}V${RY - 2}`) + box(L[0], RY, L[1], RH, w.moves);
  if (w.kept) {
    o += line(`M${rc} ${OY + OH}V${RY - 2}`) + box(R[0], RY, R[1], RH, w.kept);
    if (pill) o += line(`M${LX + LW} ${pill}H378V${RY + RH / 2}H${R[0] + R[1] + 2}`);
  }
  const end = RY + RH + 20, from = w.kept ? RY + RH : OY + OH;
  o += line(`M${lc} ${RY + RH}V${end}H10V${SY + SH / 2}H${SX[0] - 2}`, "next") + line(`M${rc} ${from}V${end}H392V${SY + SH / 2}H${SX[2] + SW + 2}`, "next");
  o += `<text class="ws" x="200" y="${end + 18}" text-anchor="middle">dashed: back in at the next tick, a hundredth of a second later</text>`;
  const says = `${w.sources.map(b => b.name).join(", ")} go into ${w.stages.map(b => b.name).join(", then ")}. Out comes ${w.hand.name.toLowerCase()} and ${(w.kept || w.keep).name.toLowerCase()}, which comes back in at the next tick.`;
  return `<svg class="wiring" viewBox="0 0 402 ${end + 28}" role="img" aria-label="${esc(says)}">
    <defs><marker id="whead" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="wh" d="M0 0L8 4L0 8z"/></marker></defs>${o}</svg>`;
}

function inside(s, id) {
  const all = s.inside, m = all.find(x => "inside-" + x.key === id) || all[0];
  return `
    <div class="stack"><a class="back" href="#${m.grid || "how"}">← ${m.grid ? "Grip: " + m.name.toLowerCase() : "How grip works"}</a><h1>How it is built</h1>
      <nav class="flip" aria-label="Which machine">${all.map(x => `<a href="#inside-${x.key}" class="${x === m ? "on" : ""}">${esc(x.name)}</a>`).join("")}</nav>
      <p>${esc(m.what)}</p></div>
    ${m.wiring ? wiring(m.wiring) : ""}
    ${m.holds ? holdsOf(m.holds) : ""}
    ${m.flow ? flowOf(m.flow) : ""}
    <div class="kinds-key small">${KINDS.map(([k, name, means]) => `<span title="${esc(means)}"><i class="k k-${k}"></i>${name}</span>`).join("")}</div>
    ${m.choices ? chosen(m.choices) : ""}
    ${m.boxes.map(b => `<section class="card stack machine">
      ${m.boxes.length > 1 ? `<h2>${esc(b.name)}</h2>` : ""}${b.says && m.boxes.length > 1 ? `<p class="small muted">${esc(b.says)}</p>` : ""}
      <div class="pipe">${side("Goes in", b.in, b.in_count)}
        ${b.kind === "net" ? layers(b.size) : `<div class="mid"><div class="rules">Rules written by hand</div></div>`}
        ${side("Comes out", b.out, b.out_count)}</div>
      <details class="all"><summary>Every value that goes in</summary>${every(b.in)}</details>
      <details class="all"><summary>Every value that comes out</summary>${every(b.out)}</details>
    </section>`).join("")}
    ${m.note ? `<p class="small muted">${esc(m.note)}</p>` : ""}`;
}

function stability(s) {
  return `<h1>Stability</h1><p>${esc(s.stability.state)}</p><p class="muted">Next: ${esc(s.stability.next)}</p>`;
}

// The function in a rough world: one row a kind of trouble, how many tries pass now and before, and what still fails.
function rough(s) {
  const r = s.rough || { rows: [] };
  const n = x => x ? `${x.pass} of ${x.tries}` : "";
  const few = (x, all) => x.things < all ? `<span class="means">the ${x.things} most fragile things only</span>` : "";
  const row = x => {
    const now = x.now || x.few, last = now || x.before;
    return `<tr><th>${esc(x.name)}<span class="means">${esc(x.what)}</span></th>
      <td>${x.before ? n(x.before) + few(x.before, r.things) : `<span class="blank">not measured</span>`}</td>
      <td>${now ? `<b>${n(now)}</b>` + few(now, r.things) : `<span class="muted">not measured again</span>`}</td>
      <td class="small">${last.fails.length ? last.fails.map(f => `<span title="${esc(f.why.join("; "))}">${esc(f.thing)}</span>`).join(", ") : `<span class="muted">nothing</span>`}</td></tr>`;
  };
  return `<p class="small"><a href="#grip">← Grip</a></p><h1>In a rough world</h1>
    ${r.says ? `<p>${esc(r.says)}</p>` : ""}
    ${r.rows.length ? `<div class="tablewrap"><table class="kinds rough">
      <thead><tr><th>What is wrong</th><th>Tries that passed before</th><th>Now</th><th>Still fails</th></tr></thead>
      <tbody>${r.rows.map(row).join("")}</tbody></table></div>
      <p class="small muted">Each row is every thing taken with one hand, two tries each (88 tries), unless it says otherwise. With nothing wrong, all pass.</p>` : `<p class="muted">Not measured yet.</p>`}
    <div class="two">
      ${(r.changed || []).length ? `<section class="card stack"><h2>What was changed</h2><ul class="plain small">${r.changed.map(x => `<li>${esc(x)}</li>`).join("")}</ul></section>` : ""}
      ${(r.still || []).length ? `<section class="card stack"><h2>What it does not bear yet</h2><ul class="plain small">${r.still.map(x => `<li>${esc(x)}</li>`).join("")}</ul></section>` : ""}
    </div>
    ${(r.not_shown || []).length ? `<section class="card stack"><h2>What this test does not say</h2><ul class="plain small">${r.not_shown.map(x => `<li>${esc(x)}</li>`).join("")}</ul></section>` : ""}`;
}

function you(s) {
  return `<h1>For you</h1>
    ${s.questions.length ? "" : `<p class="muted">Nothing is waiting for you.</p>`}
    ${s.questions.map(q => `<div class="card question"><h2>${esc(q.ask)}</h2><p>${esc(q.why)}</p></div>`).join("")}`;
}

// The Timeline: one unbroken line down the middle of the page, newest at the top, as long as the work took (PX a
// minute); its colour says what was being done. Marks are ticks across the line with a small box beside it: what the
// owner wrote on the right; what a piece of work came to, the checks and the hand's versions on the left. Where
// time is left out (sleep, waiting for an answer) the line has a small squiggle. Measured from the chat's own record
// (web/worklog.py). The owner's design (2026-11-23): a line, not rows.
const PX = 14, GAP_S = 900;
const hm = m => { m = Math.round(m); return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, "0")} min`; };
const at = t => new Date(t * 1000);
const hhmm = t => at(t).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
const day = t => at(t).toLocaleDateString("en-GB", { day: "numeric", month: "short" });
const OUTCOME = { solved: ["clean", "Solved"], partly: ["moves", "Partly"], "not solved": ["fails", "Not solved"] };
const SQUIGGLE = `<svg viewBox="0 0 24 14" width="24" height="14" aria-hidden="true"><path d="M2 4 q5 -5 10 0 t10 0 M2 10 q5 -5 10 0 t10 0" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>`;

function timeline(s) {
  const L = s.log;
  if (L.error) return `<h1>Timeline</h1><p class="error">The chat's record could not be read: ${esc(L.error)}</p>`;
  const name = Object.fromEntries(L.kinds.map(k => [k.key, k.name])), steps = L.steps;
  let sum = 0;
  const from = steps.map(x => { const a = sum; sum += x.minutes; return a; });      // minutes of work before each step
  const total = sum, H = Math.round(total * PX), y = m => Math.round((total - m) * PX);
  const worked = t => {                                  // minutes of work done by clock time t
    let m = 0;
    for (let i = 0; i < steps.length && t > steps[i].start; i++)
      m = from[i] + steps[i].minutes * Math.min(1, (t - steps[i].start) / Math.max(1, steps[i].end - steps[i].start));
    return m;
  };
  const line = steps.map((x, i) => `<span class="tl-seg t-${x.kind}" style="top:${y(from[i] + x.minutes)}px;height:${Math.max(1, y(from[i]) - y(from[i] + x.minutes))}px"
      title="${esc(name[x.kind])}, ${hm(Math.max(1, x.minutes))}, from ${hhmm(x.start)}"></span>`).join("");
  const breaks = steps.map((x, i) => i && x.start - steps[i - 1].end > GAP_S
    ? `<span class="tl-break" style="top:${y(from[i]) - 7}px" title="${hm((x.start - steps[i - 1].end) / 60)} left out: asleep, or waiting for an answer">${SQUIGGLE}</span>` : "").join("");
  const box = m => {
    const [level, word] = OUTCOME[m.outcome] || [];
    const words = m.kind === "you" ? esc(m.words)
      : m.kind === "done" ? `${level ? mark(level) + " <b>" + word + "</b> " : ""}${esc(m.words)}`
      : m.kind === "check" ? `<b>${m.every_time} of ${m.things}</b> pass every time` : `<b>${esc(m.words)}</b>`;
    return `<div class="tl-box ${m.kind}" data-y="${y(worked(m.at))}" data-t="${m.at}" title="${esc(m.kind === "hand" ? m.what : m.words)}">
      <span class="tl-time">${m.kind === "you" ? "You · " : ""}${day(m.at)} ${hhmm(m.at)}</span><span class="tl-words">${words}</span></div>`;
  };
  const check = [...L.marks].reverse().find(m => m.kind === "check"), hand = [...L.marks].reverse().find(m => m.kind === "hand");
  const g = s.grip, now = g && g.levels ? { things: g.things - g.levels.filter(l => l.key === "later").reduce((n, l) => n + l.count, 0), pass: g.levels.filter(l => l.key === "clean" || l.key === "moves").reduce((n, l) => n + l.count, 0) } : null;
  return `
    <h1>Timeline</h1>
    <p><b>Now</b> · ${now ? `${now.pass} of ${now.things} things pass every time` : check ? `${check.every_time} of ${check.things} things pass every time` : ""}${hand ? ` · ${esc(hand.words)}` : ""}</p>
    <div class="tl-key">${L.kinds.map(k => `<span><i class="sw t-${k.key}"></i>${esc(k.name)}</span>`).join("")}<span><i class="sw sq">${SQUIGGLE}</i>Time left out</span></div>
    <div class="tl" style="height:${H + 24}px"><svg class="tl-leads" aria-hidden="true"></svg>
      <div class="tl-line" style="height:${H}px">${line}${breaks}</div>${L.marks.map(box).join("")}</div>`;
}

// The boxes beside the line: each at its tick, pushed down only as far as it must be to clear the box above it, and
// tied to its tick by a thin lead. On a narrow screen the line stands at the left and every box is on its right.
function layTimeline() {
  const root = document.querySelector(".tl");
  if (!root) return;
  const W = root.clientWidth, narrow = W < 640, cx = narrow ? 14 : Math.round(W / 2), reach = 30;
  root.style.setProperty("--cx", cx + "px");
  let leads = "", bottom = 0;
  for (const side of ["left", "right"]) {
    const mine = [...root.querySelectorAll(".tl-box")].filter(b => (narrow || b.classList.contains("you") ? "right" : "left") === side)
      .sort((a, b) => a.dataset.y - b.dataset.y || b.dataset.t - a.dataset.t);        // top first; of two at one place, the later
    let floor = -1e9;
    for (const b of mine) {
      b.style.left = side === "right" ? cx + reach + "px" : "0px";
      b.style.width = (side === "right" ? W - cx - reach : cx - reach) + "px";
      b.classList.toggle("left", side === "left");
      const tick = +b.dataset.y, h = b.offsetHeight, top = Math.max(tick - 12, floor);
      b.style.top = top + "px";
      floor = top + h + 6; bottom = Math.max(bottom, floor);
      const dir = side === "right" ? 1 : -1;
      leads += `<path class="lead" d="M${cx + dir * 7} ${tick} L${cx + dir * 16} ${tick} L${cx + dir * (reach - 4)} ${top + 12}"/><path class="tick ${b.classList.contains("you") ? "you" : ""}" d="M${cx - 9} ${tick} L${cx + 9} ${tick}"/>`;
    }
  }
  root.style.height = Math.max(root.offsetHeight, bottom + 8) + "px";
  const svg = root.querySelector(".tl-leads");
  svg.setAttribute("viewBox", `0 0 ${W} ${root.offsetHeight}`);
  svg.setAttribute("width", W); svg.setAttribute("height", root.offsetHeight);
  svg.innerHTML = leads;
}
window.addEventListener("resize", () => { clearTimeout(layTimeline.wait); layTimeline.wait = setTimeout(layTimeline, 150); });

// A link opens a view at its top; Back (and Forward) return to where the page was scrolled. The grids (Grip, the
// archive) always come back where they were left, however they are reached: the owner looks at one thing after
// another from them, and "← Grip" is a link, not Back (2026-11-23). Remembered for the tab, so a reload keeps it.
let here = null, linked = false;
let scrolled = {};
try { scrolled = JSON.parse(sessionStorage.getItem("scrolled") || "{}"); } catch (e) { scrolled = {}; }
const GRIDS = ["grip", "old", "net", "mover"];
const remember = () => {
  if (here === null) return;
  scrolled[here] = window.scrollY;
  try { sessionStorage.setItem("scrolled", JSON.stringify(scrolled)); } catch (e) { /* a private window: kept for this page only */ }
};
document.addEventListener("click", e => { if (e.target.closest && e.target.closest("a[href^='#']")) { remember(); linked = true; } });
window.addEventListener("pagehide", remember);
if ("scrollRestoration" in history) history.scrollRestoration = "manual";

async function show() {
  const id = location.hash.slice(1) || "home";
  if (!linked) remember();                               // (a click on a link has already remembered, before the address changed)
  let s;
  try {
    s = await (await fetch("/api/status")).json();
  } catch (e) {
    view.innerHTML = `<h1>The website's server is not answering</h1><p class="muted">Start it with: python3 web/server.py</p>`;
    return;
  }
  if (s.error) { view.innerHTML = `<h1>Something is broken</h1><p class="error">${esc(s.error)}</p>`; return; }
  const part = /^(grip|old|how|net|mover|inside|rough)/.test(id) ? "grip" : id;
  document.querySelectorAll("[data-nav]").forEach(a => a.classList.toggle("here", a.dataset.nav === part));
  const w = document.getElementById("waiting");
  w.hidden = !s.questions.length; w.textContent = s.questions.length;
  view.innerHTML = id === "home" ? home(s) : id === "grip" ? grip(s) : id === "net" ? net(s) : id === "mover" ? mover(s) : id === "old" ? old(s) : id === "how" ? how(s) : /^inside/.test(id) ? inside(s, id)
    : /^(grip|old|net|mover)-/.test(id) ? group(s, id) : id === "stability" ? stability(s) : id === "you" ? you(s) : id === "rough" ? rough(s) : id === "log" ? timeline(s) : home(s);
  document.title = { home: "Robot", grip: "Grip · Robot", stability: "Stability · Robot", you: "For you · Robot", log: "Timeline · Robot" }[part] || "Robot";
  layTimeline();
  window.scrollTo(0, linked && !GRIDS.includes(id) ? 0 : scrolled[id] || 0);
  here = id; linked = false;
}

window.addEventListener("hashchange", show);
show();
