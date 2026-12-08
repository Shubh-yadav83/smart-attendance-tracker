const $ = id => document.getElementById(id);
let students = [];

function showRows() {
  const q = $("search").value.toLowerCase();
  $("rows").innerHTML = students
    .filter(s => `${s.roll} ${s.name}`.toLowerCase().includes(q))
    .map(s => `<tr class="${s.percent < 75 ? "low" : ""}"><td>${s.roll}</td><td>${s.name}</td><td>${s.percent}%</td></tr>`)
    .join("");
}

function fill(select, items) {
  if (!select.options.length) items.forEach(([value, text]) => select.add(new Option(text, value)));
}

async function load() {
  try {
    const data = await (await fetch("/api/report")).json();
    students = data.students;
    $("stats").textContent = `Class average ${data.mean}%, ${data.defaulters.length} below 75%, weakest subject: ${data.worst}`;
    fill($("roll"), data.roster.map(s => [s.roll, `${s.roll} - ${s.name}`]));
    fill($("subject"), data.subjects.map(s => [s, s]));
    for (const name of ["subject", "trend", "students"]) $(`${name}Chart`).src = `/${name}.png?t=${Date.now()}`;
    showRows();
  } catch {
    $("stats").textContent = "Cannot reach the server. Run app.py and choose option 1.";
  }
}

$("form").addEventListener("submit", async event => {
  event.preventDefault();
  const body = Object.fromEntries(["date", "roll", "subject", "status"].map(id => [id, $(id).value]));
  try {
    const response = await fetch("/api/mark", { method: "POST", body: JSON.stringify(body) });
    $("message").textContent = (await response.json()).message;
    await load();
  } catch {
    $("message").textContent = "Not saved. Check that app.py is still running.";
  }
});

$("search").addEventListener("input", showRows);
$("date").valueAsDate = new Date();
load();
