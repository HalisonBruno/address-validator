"""
app.py  –  Address Validator & Cleaner  |  Web Interface
Run:  python app.py
Then open:  http://localhost:5001
"""

import csv
import io
import json
from flask import Flask, render_template_string, request, jsonify
from validator import AddressProcessor

app = Flask(__name__)

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Address Validator & Cleaner</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --bg:      #f5f4ef;
    --bg2:     #eceae2;
    --bg3:     #e2e0d6;
    --card:    #ffffff;
    --border:  #d4d1c4;
    --accent:  #1a1a2e;
    --green:   #2d6a4f;
    --red:     #c1121f;
    --orange:  #e76f51;
    --muted:   #6b6860;
    --text:    #1a1a1a;
    --mono:    'IBM Plex Mono', monospace;
    --sans:    'Space Grotesk', sans-serif;
    --radius:  8px;
  }

  body {
    background: var(--bg);
    color: var(--text);
    font-family: var(--sans);
    min-height: 100vh;
  }

  /* ── Header ── */
  header {
    background: var(--accent);
    padding: 18px 40px;
    display: flex;
    align-items: center;
    gap: 14px;
  }
  .logo {
    width: 34px; height: 34px;
    background: #e2e0d6;
    border-radius: 6px;
    display: grid; place-items: center;
    font-size: 18px;
    flex-shrink: 0;
  }
  header h1 { color: #f5f4ef; font-size: 17px; font-weight: 700; }
  header p  { color: #9b9894; font-size: 12px; font-family: var(--mono); margin-top: 1px; }
  .ver {
    margin-left: auto;
    background: #2a2a44;
    color: #9b9894;
    font-family: var(--mono);
    font-size: 11px;
    padding: 4px 10px;
    border-radius: 4px;
  }

  /* ── Layout ── */
  main {
    max-width: 1200px;
    margin: 0 auto;
    padding: 32px 40px;
    display: grid;
    grid-template-columns: 340px 1fr;
    gap: 24px;
    align-items: start;
  }

  /* ── Cards ── */
  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
  }
  .card-head {
    background: var(--bg2);
    border-bottom: 1px solid var(--border);
    padding: 12px 18px;
    font-size: 10px;
    font-family: var(--mono);
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: .1em;
  }
  .card-body { padding: 20px; }

  /* ── Input area ── */
  .input-hint {
    font-size: 11px;
    font-family: var(--mono);
    color: var(--muted);
    margin-bottom: 8px;
  }
  textarea {
    width: 100%;
    height: 200px;
    background: var(--bg);
    border: 1.5px solid var(--border);
    border-radius: 6px;
    padding: 12px;
    font-family: var(--mono);
    font-size: 12px;
    color: var(--text);
    resize: vertical;
    outline: none;
    transition: border-color .2s;
    line-height: 1.6;
  }
  textarea:focus { border-color: var(--accent); }
  textarea::placeholder { color: #b0ada4; }

  /* filter row */
  .filter-row {
    margin-top: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  label.field-label {
    font-size: 10px;
    font-family: var(--mono);
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: .08em;
    display: block;
    margin-bottom: 5px;
  }
  select, input[type=text] {
    width: 100%;
    background: var(--bg);
    border: 1.5px solid var(--border);
    color: var(--text);
    border-radius: 6px;
    padding: 9px 11px;
    font-size: 13px;
    font-family: var(--mono);
    outline: none;
    transition: border-color .2s;
    appearance: none;
  }
  select:focus, input[type=text]:focus { border-color: var(--accent); }

  /* run button */
  .btn-run {
    margin-top: 18px;
    width: 100%;
    padding: 13px;
    background: var(--accent);
    color: #f5f4ef;
    font-family: var(--sans);
    font-weight: 700;
    font-size: 14px;
    border: none;
    border-radius: var(--radius);
    cursor: pointer;
    transition: opacity .2s, transform .1s;
    display: flex; align-items: center; justify-content: center; gap: 8px;
  }
  .btn-run:hover { opacity: .88; }
  .btn-run:active { transform: scale(.98); }
  .btn-run:disabled { opacity: .4; cursor: not-allowed; }

  /* ── Stats bar ── */
  .stats-bar {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1px;
    background: var(--border);
    border-radius: 6px;
    overflow: hidden;
    margin-top: 16px;
  }
  .stat {
    background: var(--bg);
    padding: 12px 8px;
    text-align: center;
  }
  .stat-value { font-size: 20px; font-weight: 700; }
  .stat-label { font-size: 10px; font-family: var(--mono); color: var(--muted); margin-top: 2px; text-transform: uppercase; }
  .sv-total  { color: var(--accent); }
  .sv-valid  { color: var(--green); }
  .sv-invalid{ color: var(--red); }
  .sv-dup    { color: var(--orange); }

  /* ── Results panel ── */
  .results-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
    min-height: 440px;
    display: flex;
    flex-direction: column;
  }
  .results-head {
    background: var(--bg2);
    border-bottom: 1px solid var(--border);
    padding: 12px 18px;
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }
  .results-title {
    font-size: 10px;
    font-family: var(--mono);
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: .1em;
  }
  .export-btns { margin-left: auto; display: flex; gap: 8px; }
  .btn-sm {
    padding: 5px 12px;
    border-radius: 4px;
    font-size: 11px;
    font-family: var(--mono);
    border: 1.5px solid var(--border);
    background: var(--card);
    color: var(--text);
    cursor: pointer;
    transition: border-color .2s, background .2s;
  }
  .btn-sm:hover { border-color: var(--accent); background: var(--bg2); }

  /* toggle */
  .toggle-row {
    display: flex;
    gap: 6px;
    align-items: center;
    margin-left: 12px;
  }
  .toggle-btn {
    padding: 4px 10px;
    border-radius: 4px;
    font-size: 11px;
    font-family: var(--mono);
    border: 1.5px solid var(--border);
    background: var(--card);
    color: var(--muted);
    cursor: pointer;
    transition: all .15s;
  }
  .toggle-btn.active { background: var(--accent); color: #f5f4ef; border-color: var(--accent); }

  /* table */
  .table-wrap { overflow-x: auto; flex: 1; }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
    font-family: var(--mono);
  }
  thead th {
    padding: 9px 14px;
    text-align: left;
    font-size: 10px;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: .08em;
    background: var(--bg2);
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
    font-weight: 500;
  }
  tbody tr { border-bottom: 1px solid var(--bg2); transition: background .1s; }
  tbody tr:hover { background: var(--bg); }
  tbody td { padding: 10px 14px; vertical-align: top; }
  .td-original { color: var(--muted); font-size: 11px; }
  .td-cleaned { color: var(--text); font-weight: 500; }
  .td-issues { color: var(--red); font-size: 11px; }
  .badge {
    display: inline-block;
    padding: 2px 7px;
    border-radius: 3px;
    font-size: 10px;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: .05em;
  }
  .badge-valid   { background: #d8f3dc; color: var(--green); }
  .badge-invalid { background: #ffe5e5; color: var(--red); }
  .badge-dup     { background: #fde8dc; color: var(--orange); }

  /* empty / loading */
  .empty-state {
    flex: 1;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    gap: 10px; padding: 60px 20px;
    color: var(--muted); font-family: var(--mono); font-size: 13px;
  }
  .empty-icon { font-size: 36px; opacity: .5; }
  .spinner {
    width: 26px; height: 26px;
    border: 2px solid var(--border);
    border-top-color: var(--accent);
    border-radius: 50%;
    animation: spin .7s linear infinite;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  footer {
    padding: 16px 40px;
    border-top: 1px solid var(--border);
    font-size: 11px;
    font-family: var(--mono);
    color: var(--muted);
    display: flex; gap: 16px;
    background: var(--bg2);
  }

  tbody tr { animation: rowIn .2s ease both; }
  @keyframes rowIn { from { opacity: 0; transform: translateY(3px); } }
</style>
</head>
<body>

<header>
  <div class="logo">✅</div>
  <div>
    <h1>Address Validator & Cleaner</h1>
    <p>Validate, clean, normalise, and deduplicate US addresses</p>
  </div>
  <span class="ver">v1.0.0</span>
</header>

<main>

  <!-- Left panel -->
  <aside>
    <div class="card">
      <div class="card-head">01 — Input</div>
      <div class="card-body">
        <p class="input-hint">One address per line. Formats accepted:</p>
        <textarea id="inputArea" placeholder="123 Main St, Austin, TX 78701
456 Oak Avenue, Los Angeles, CA 90001
1600 Pennsylvania Ave, Washington, DC 20500
742 Evergreen Terrace, Springfield, IL 62704"></textarea>

        <div class="filter-row">
          <div>
            <label class="field-label">State filter (optional)</label>
            <input type="text" id="stateFilter" placeholder="e.g. CA — leave empty for all states" maxlength="2">
          </div>
          <div>
            <label class="field-label">Show results</label>
            <select id="showFilter">
              <option value="all">All results</option>
              <option value="valid">Valid only</option>
              <option value="invalid">Invalid only</option>
            </select>
          </div>
        </div>

        <button class="btn-run" id="runBtn" onclick="runValidation()">
          ✦ Validate Addresses
        </button>

        <div class="stats-bar" id="statsBar" style="display:none">
          <div class="stat"><div class="stat-value sv-total" id="stTotal">0</div><div class="stat-label">Total</div></div>
          <div class="stat"><div class="stat-value sv-valid" id="stValid">0</div><div class="stat-label">Valid</div></div>
          <div class="stat"><div class="stat-value sv-invalid" id="stInvalid">0</div><div class="stat-label">Invalid</div></div>
          <div class="stat"><div class="stat-value sv-dup" id="stDup">0</div><div class="stat-label">Dupes</div></div>
        </div>
      </div>
    </div>
  </aside>

  <!-- Results panel -->
  <section class="results-card" id="resultsCard">
    <div class="results-head">
      <span class="results-title">02 — Results</span>
      <div class="toggle-row" id="toggleRow" style="display:none">
        <button class="toggle-btn active" id="tbAll"     onclick="filterView('all')">All</button>
        <button class="toggle-btn"        id="tbValid"   onclick="filterView('valid')">Valid</button>
        <button class="toggle-btn"        id="tbInvalid" onclick="filterView('invalid')">Invalid</button>
      </div>
      <div class="export-btns" id="exportBtns" style="display:none">
        <button class="btn-sm" onclick="exportCSV()">⬇ CSV</button>
        <button class="btn-sm" onclick="exportJSON()">⬇ JSON</button>
      </div>
    </div>

    <div class="empty-state" id="emptyState">
      <div class="empty-icon">🗂</div>
      <span>Paste addresses and click Validate</span>
    </div>
    <div class="empty-state" id="loadingState" style="display:none">
      <div class="spinner"></div>
      <span>Validating…</span>
    </div>

    <div class="table-wrap" id="tableWrap" style="display:none">
      <table>
        <thead>
          <tr>
            <th>Status</th>
            <th>Original</th>
            <th>Cleaned</th>
            <th>Issues</th>
          </tr>
        </thead>
        <tbody id="tableBody"></tbody>
      </table>
    </div>
  </section>

</main>

<footer>
  <span>address-validator</span>
  <span>·</span>
  <span id="footerTxt">Ready</span>
</footer>

<script>
  let allResults = [];

  async function runValidation() {
    const raw = document.getElementById('inputArea').value.trim();
    if (!raw) return;

    setState('loading');
    document.getElementById('runBtn').disabled = true;

    const lines = raw.split('\n').map(l => l.trim()).filter(Boolean);
    const addresses = lines.map(line => parseAddressLine(line));
    const stateFilter = document.getElementById('stateFilter').value.trim().toUpperCase();

    try {
      const res = await fetch('/validate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ addresses, state_filter: stateFilter || null }),
      });
      const data = await res.json();
      allResults = data.results;
      renderTable(allResults, data);
    } catch (err) {
      alert('Error: ' + err.message);
      setState('empty');
    } finally {
      document.getElementById('runBtn').disabled = false;
    }
  }

  function parseAddressLine(line) {
    const parts = line.split(',').map(p => p.trim());

    // "Street, City, ST 12345"
    if (parts.length >= 3) {
      const last = parts[parts.length - 1].trim();
      const stateZip = last.match(/^([A-Za-z]{2})\s+(\S+)$/);
      if (stateZip) {
        return {
          street:   parts[0],
          city:     parts.slice(1, -1).join(', '),
          state:    stateZip[1].toUpperCase(),
          zip_code: stateZip[2],
        };
      }
    }

    // "Street, City, ST"  (no zip)
    if (parts.length >= 3) {
      const last = parts[parts.length - 1].trim();
      if (/^[A-Za-z]{2}$/.test(last)) {
        return {
          street:   parts[0],
          city:     parts.slice(1, -1).join(', '),
          state:    last.toUpperCase(),
          zip_code: '',
        };
      }
    }

    if (parts.length === 2) {
      return { street: parts[0], city: parts[1], state: '', zip_code: '' };
    }

    return { street: line, city: '', state: '', zip_code: '' };
  }

  function renderTable(results, summary) {
    const showFilter = document.getElementById('showFilter').value;
    const filtered = showFilter === 'all' ? results
      : results.filter(r => showFilter === 'valid' ? r.is_valid : !r.is_valid);

    const body = document.getElementById('tableBody');
    body.innerHTML = '';

    filtered.forEach((r, i) => {
      const isDup = r.issues && r.issues.includes('Duplicate removed');
      const badgeCls = isDup ? 'badge-dup' : (r.is_valid ? 'badge-valid' : 'badge-invalid');
      const badgeTxt = isDup ? 'duplicate' : (r.is_valid ? 'valid' : 'invalid');
      const tr = document.createElement('tr');
      tr.style.animationDelay = i * 15 + 'ms';
      tr.innerHTML = `
        <td><span class="badge ${badgeCls}">${badgeTxt}</span></td>
        <td class="td-original">${esc(r.original)}</td>
        <td class="td-cleaned">${esc(r.cleaned) || '—'}</td>
        <td class="td-issues">${esc(r.issues) || ''}</td>`;
      body.appendChild(tr);
    });

    document.getElementById('stTotal').textContent   = summary.total;
    document.getElementById('stValid').textContent   = summary.valid;
    document.getElementById('stInvalid').textContent = summary.invalid;
    document.getElementById('stDup').textContent     = summary.duplicates;
    document.getElementById('statsBar').style.display = 'grid';
    document.getElementById('toggleRow').style.display = '';
    document.getElementById('exportBtns').style.display = '';
    document.getElementById('footerTxt').textContent =
      `${summary.total} processed · ${summary.valid} valid · ${summary.duplicates} duplicates removed`;

    setState('results');
  }

  function filterView(mode) {
    ['tbAll','tbValid','tbInvalid'].forEach(id =>
      document.getElementById(id).classList.remove('active'));
    document.getElementById('tb' + mode.charAt(0).toUpperCase() + mode.slice(1)).classList.add('active');
    const filtered = mode === 'all' ? allResults
      : allResults.filter(r => mode === 'valid' ? r.is_valid : !r.is_valid);
    const body = document.getElementById('tableBody');
    body.innerHTML = '';
    filtered.forEach((r, i) => {
      const isDup = r.issues && r.issues.includes('Duplicate removed');
      const badgeCls = isDup ? 'badge-dup' : (r.is_valid ? 'badge-valid' : 'badge-invalid');
      const badgeTxt = isDup ? 'duplicate' : (r.is_valid ? 'valid' : 'invalid');
      const tr = document.createElement('tr');
      tr.style.animationDelay = i * 15 + 'ms';
      tr.innerHTML = `
        <td><span class="badge ${badgeCls}">${badgeTxt}</span></td>
        <td class="td-original">${esc(r.original)}</td>
        <td class="td-cleaned">${esc(r.cleaned) || '—'}</td>
        <td class="td-issues">${esc(r.issues) || ''}</td>`;
      body.appendChild(tr);
    });
  }

  function setState(s) {
    document.getElementById('emptyState').style.display   = s === 'empty'   ? '' : 'none';
    document.getElementById('loadingState').style.display = s === 'loading'  ? '' : 'none';
    document.getElementById('tableWrap').style.display    = s === 'results'  ? '' : 'none';
  }

  function exportCSV() {
    if (!allResults.length) return;
    const headers = ['original','street','city','state','zip_code','cleaned','is_valid','status','issues'];
    const rows = [headers.join(','), ...allResults.map(r =>
      headers.map(h => `"${(r[h] ?? '').toString().replace(/"/g, '""')}"`).join(',')
    )];
    download(rows.join('\n'), 'validated_addresses.csv', 'text/csv');
  }

  function exportJSON() {
    if (!allResults.length) return;
    download(JSON.stringify(allResults, null, 2), 'validated_addresses.json', 'application/json');
  }

  function download(content, name, type) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([content], { type }));
    a.download = name; a.click();
  }

  function esc(s) {
    return (s ?? '').toString()
      .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  }
</script>
</body>
</html>"""


@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/validate", methods=["POST"])
def validate_route():
    data         = request.get_json()
    addresses    = data.get("addresses", [])
    state_filter = data.get("state_filter") or None

    processor = AddressProcessor(state_filter=state_filter)
    result    = processor.process(addresses)

    return jsonify({
        "results":    [r.to_dict() for r in result["results"]],
        "total":      result["total"],
        "valid":      result["valid"],
        "invalid":    result["invalid"],
        "duplicates": result["duplicates"],
    })


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  Address Validator & Cleaner  –  Web Interface")
    print("=" * 50)
    print("  Open in your browser:")
    print("  → http://localhost:5001")
    print("=" * 50 + "\n")
    app.run(debug=False, port=5001)