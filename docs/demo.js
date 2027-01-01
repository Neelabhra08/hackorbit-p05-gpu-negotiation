/* Interactive GPU scheduler: JS port of hackorbit/p05_gpu/optimizer.py */
const SLOTS = [2, 3, 5, 6];
const SHORT = { Atlas: 1, Boreal: 2, Cobalt: 0 };
const GROUPS = ["Atlas", "Boreal", "Cobalt"];

function options(consecutive) {
  const atlas = [{ s: [], r: "lim" }, { s: [2], r: "full" }, { s: [3], r: "lim" }, { s: [2, 3], r: "full" }];
  const pairs = consecutive ? [[2, 3]] : [[2, 3], [2, 5], [3, 5]];
  const boreal = pairs.map(p => ({ s: p, r: "full" })).concat([
    { s: [2], r: "lim" }, { s: [3], r: "lim" }, { s: [5], r: "lim" }, { s: [], r: "none" }
  ]);
  const cobalt = [{ s: [5], r: "lim" }, { s: [6], r: "lim" }, { s: [5, 6], r: "full" }, { s: [], r: "none" }];
  return { Atlas: atlas, Boreal: boreal, Cobalt: cobalt };
}

function search(o) {
  const scored = [];
  for (const a of o.Atlas) for (const b of o.Boreal) for (const c of o.Cobalt) {
    const alloc = { Atlas: a, Boreal: b, Cobalt: c };
    const used = a.s.concat(b.s, c.s);
    if (new Set(used).size !== used.length) continue;
    if (used.some(s => SLOTS.indexOf(s) === -1)) continue;
    const covered = GROUPS.filter(g => alloc[g].r !== "none").length;
    const fulls = GROUPS.filter(g => alloc[g].r === "full");
    const tie = fulls.reduce((sum, g) => sum + SHORT[g], 0);
    scored.push({ alloc: alloc, covered: covered, fulls: fulls.length, tie: tie });
  }
  scored.sort((x, y) => (y.covered - x.covered) || (y.fulls - x.fulls) || (y.tie - x.tie));
  return scored;
}

function render(consecutive) {
  const best = search(options(consecutive))[0];
  let html = "<table><tr><th>Group</th><th>Result</th><th>Slots</th><th>Shortfalls</th></tr>";
  for (const g of GROUPS) {
    const o = best.alloc[g];
    html += "<tr><td><b>" + g + "</b></td><td>" + o.r + "</td><td>" +
      (o.s.length ? o.s.join(", ") : ": ") + "</td><td>" + SHORT[g] + "</td></tr>";
  }
  html += "</table>";
  html += "<div class=\"verdict good\">Score (coverage, fulls, tie-break) = (" + best.covered + ", " +
    best.fulls + ", " + best.tie + ")</div>";
  const note = consecutive
    ? "Benchmark epoch 2: Boreal-full needs consecutive slots -> only {2,3}, the slot Atlas wanted. Atlas keeps its limited result from slot 1, Cobalt takes {5,6}: still two full runs, tie-break 2. The Python coordinator must match this exact benchmark. Slots shown are newly granted ones."
    : "Benchmark epoch 1: Atlas already ran slot 1, so slot 2 completes its full run; Boreal splits its full run across 3 and 5; Cobalt gets a limited result. Two full runs, tie-break 3. The Python coordinator must match this exact benchmark. Slots shown are newly granted ones.";
  document.getElementById("demo-output").innerHTML = html + "<p class=\"muted\">" + note + "</p>";
  document.querySelectorAll("#interactive button").forEach(b => b.classList.remove("active"));
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("btn-pre").addEventListener("click", event => {
    render(false);
    event.target.classList.add("active");
  });
  document.getElementById("btn-post").addEventListener("click", event => {
    render(true);
    event.target.classList.add("active");
  });
  render(false);
  document.getElementById("btn-pre").classList.add("active");
});
