import os
import random
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

# Baza zawodników: imię, pozycja, ocena, narodowość, liga, typ karty
PLAYERS = [
    # GK (Bramkarze)
    {"id": 1, "name": "Szczęsny", "pos": "GK", "ovr": 86, "nat": "PL", "league": "LaLiga", "tier": "gold"},
    {"id": 2, "name": "Courtois", "pos": "GK", "ovr": 90, "nat": "BE", "league": "LaLiga", "tier": "gold"},
    {"id": 3, "name": "Alisson", "pos": "GK", "ovr": 89, "nat": "BR", "league": "Premier", "tier": "gold"},
    {"id": 4, "name": "Donnarumma", "pos": "GK", "ovr": 89, "nat": "IT", "league": "Ligue1", "tier": "gold"},
    {"id": 5, "name": "Neuer", "pos": "GK", "ovr": 87, "nat": "DE", "league": "Bundes", "tier": "gold"},
    {"id": 6, "name": "Yashin", "pos": "GK", "ovr": 94, "nat": "RU", "league": "ICON", "tier": "icon"},
    {"id": 7, "name": "Buffon", "pos": "GK", "ovr": 92, "nat": "IT", "league": "ICON", "tier": "icon"},

    # LB (Lewi obrońcy)
    {"id": 10, "name": "Theo Hernández", "pos": "LB", "ovr": 88, "nat": "FR", "league": "SerieA", "tier": "special"},
    {"id": 11, "name": "Davies", "pos": "LB", "ovr": 85, "nat": "CA", "league": "Bundes", "tier": "gold"},
    {"id": 12, "name": "Grimaldo", "pos": "LB", "ovr": 87, "nat": "ES", "league": "Bundes", "tier": "special"},
    {"id": 13, "name": "Robertson", "pos": "LB", "ovr": 85, "nat": "SC", "league": "Premier", "tier": "gold"},
    {"id": 14, "name": "Roberto Carlos", "pos": "LB", "ovr": 92, "nat": "BR", "league": "ICON", "tier": "icon"},
    {"id": 15, "name": "Mendy", "pos": "LB", "ovr": 84, "nat": "FR", "league": "LaLiga", "tier": "gold"},

    # CB (Środkowi obrońcy - 2 sloty, więc większa pula)
    {"id": 20, "name": "Van Dijk", "pos": "CB", "ovr": 90, "nat": "NL", "league": "Premier", "tier": "special"},
    {"id": 21, "name": "Saliba", "pos": "CB", "ovr": 88, "nat": "FR", "league": "Premier", "tier": "gold"},
    {"id": 22, "name": "Rüdiger", "pos": "CB", "ovr": 88, "nat": "DE", "league": "LaLiga", "tier": "gold"},
    {"id": 23, "name": "Rúben Dias", "pos": "CB", "ovr": 88, "nat": "PT", "league": "Premier", "tier": "gold"},
    {"id": 24, "name": "Bastoni", "pos": "CB", "ovr": 87, "nat": "IT", "league": "SerieA", "tier": "gold"},
    {"id": 25, "name": "Araujo", "pos": "CB", "ovr": 86, "nat": "UY", "league": "LaLiga", "tier": "gold"},
    {"id": 26, "name": "Kiwior", "pos": "CB", "ovr": 82, "nat": "PL", "league": "Premier", "tier": "gold"},
    {"id": 27, "name": "Maldini", "pos": "CB", "ovr": 94, "nat": "IT", "league": "ICON", "tier": "icon"},
    {"id": 28, "name": "Ferdinand", "pos": "CB", "ovr": 91, "nat": "EN", "league": "ICON", "tier": "icon"},
    {"id": 29, "name": "Marquinhos", "pos": "CB", "ovr": 87, "nat": "BR", "league": "Ligue1", "tier": "gold"},

    # RB (Prawi obrońcy)
    {"id": 30, "name": "Hakimi", "pos": "RB", "ovr": 87, "nat": "MA", "league": "Ligue1", "tier": "special"},
    {"id": 31, "name": "Carvajal", "pos": "RB", "ovr": 87, "nat": "ES", "league": "LaLiga", "tier": "gold"},
    {"id": 32, "name": "Alexander-Arnold", "pos": "RB", "ovr": 87, "nat": "EN", "league": "Premier", "tier": "gold"},
    {"id": 33, "name": "Frimpong", "pos": "RB", "ovr": 86, "nat": "NL", "league": "Bundes", "tier": "special"},
    {"id": 34, "name": "Cash", "pos": "RB", "ovr": 82, "nat": "PL", "league": "Premier", "tier": "gold"},
    {"id": 35, "name": "Cafu", "pos": "RB", "ovr": 93, "nat": "BR", "league": "ICON", "tier": "icon"},

    # CM (Środkowi pomocnicy - 3 sloty, duża pula)
    {"id": 40, "name": "Bellingham", "pos": "CM", "ovr": 91, "nat": "EN", "league": "LaLiga", "tier": "special"},
    {"id": 41, "name": "Rodri", "pos": "CM", "ovr": 91, "nat": "ES", "league": "Premier", "tier": "special"},
    {"id": 42, "name": "De Bruyne", "pos": "CM", "ovr": 90, "nat": "BE", "league": "Premier", "tier": "gold"},
    {"id": 43, "name": "Valverde", "pos": "CM", "ovr": 89, "nat": "UY", "league": "LaLiga", "tier": "gold"},
    {"id": 44, "name": "Pedri", "pos": "CM", "ovr": 88, "nat": "ES", "league": "LaLiga", "tier": "gold"},
    {"id": 45, "name": "Wirtz", "pos": "CM", "ovr": 89, "nat": "DE", "league": "Bundes", "tier": "special"},
    {"id": 46, "name": "Musiala", "pos": "CM", "ovr": 88, "nat": "DE", "league": "Bundes", "tier": "gold"},
    {"id": 47, "name": "Barella", "pos": "CM", "ovr": 87, "nat": "IT", "league": "SerieA", "tier": "gold"},
    {"id": 48, "name": "Zieliński", "pos": "CM", "ovr": 84, "nat": "PL", "league": "SerieA", "tier": "gold"},
    {"id": 49, "name": "Ødegaard", "pos": "CM", "ovr": 89, "nat": "NO", "league": "Premier", "tier": "gold"},
    {"id": 50, "name": "Zidane", "pos": "CM", "ovr": 95, "nat": "FR", "league": "ICON", "tier": "icon"},
    {"id": 51, "name": "Gullit", "pos": "CM", "ovr": 93, "nat": "NL", "league": "ICON", "tier": "icon"},
    {"id": 52, "name": "Modrić", "pos": "CM", "ovr": 87, "nat": "HR", "league": "LaLiga", "tier": "gold"},

    # LW (Lewi skrzydłowi)
    {"id": 60, "name": "Vinícius Jr", "pos": "LW", "ovr": 91, "nat": "BR", "league": "LaLiga", "tier": "special"},
    {"id": 61, "name": "Rafael Leão", "pos": "LW", "ovr": 87, "nat": "PT", "league": "SerieA", "tier": "gold"},
    {"id": 62, "name": "Son", "pos": "LW", "ovr": 88, "nat": "KR", "league": "Premier", "tier": "gold"},
    {"id": 63, "name": "Kvaratskhelia", "pos": "LW", "ovr": 87, "nat": "GE", "league": "Ligue1", "tier": "gold"},
    {"id": 64, "name": "Zalewski", "pos": "LW", "ovr": 81, "nat": "PL", "league": "SerieA", "tier": "gold"},
    {"id": 65, "name": "Ronaldinho", "pos": "LW", "ovr": 94, "nat": "BR", "league": "ICON", "tier": "icon"},

    # ST (Napastnicy)
    {"id": 70, "name": "Mbappé", "pos": "ST", "ovr": 92, "nat": "FR", "league": "LaLiga", "tier": "special"},
    {"id": 71, "name": "Haaland", "pos": "ST", "ovr": 91, "nat": "NO", "league": "Premier", "tier": "special"},
    {"id": 72, "name": "Lewandowski", "pos": "ST", "ovr": 89, "nat": "PL", "league": "LaLiga", "tier": "special"},
    {"id": 73, "name": "Kane", "pos": "ST", "ovr": 90, "nat": "EN", "league": "Bundes", "tier": "gold"},
    {"id": 74, "name": "Lautaro", "pos": "ST", "ovr": 89, "nat": "AR", "league": "SerieA", "tier": "gold"},
    {"id": 75, "name": "Ronaldo R9", "pos": "ST", "ovr": 95, "nat": "BR", "league": "ICON", "tier": "icon"},
    {"id": 76, "name": "Henry", "pos": "ST", "ovr": 93, "nat": "FR", "league": "ICON", "tier": "icon"},

    # RW (Prawi skrzydłowi)
    {"id": 80, "name": "Salah", "pos": "RW", "ovr": 90, "nat": "EG", "league": "Premier", "tier": "special"},
    {"id": 81, "name": "Saka", "pos": "RW", "ovr": 88, "nat": "EN", "league": "Premier", "tier": "gold"},
    {"id": 82, "name": "Lamine Yamal", "pos": "RW", "ovr": 88, "nat": "ES", "league": "LaLiga", "tier": "special"},
    {"id": 83, "name": "Dembélé", "pos": "RW", "ovr": 87, "nat": "FR", "league": "Ligue1", "tier": "gold"},
    {"id": 84, "name": "Foden", "pos": "RW", "ovr": 88, "nat": "EN", "league": "Premier", "tier": "gold"},
    {"id": 85, "name": "Messi", "pos": "RW", "ovr": 91, "nat": "AR", "league": "ICON", "tier": "icon"},
]

HTML = """
<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <title>FUT Draft Python</title>
  <style>
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #0b132b;
      color: #fff;
      min-height: 100dvh;
      display: flex;
      flex-direction: column;
      padding: env(safe-area-inset-top) 10px env(safe-area-inset-bottom) 10px;
    }
    header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 12px 6px 8px;
    }
    h1 { font-size: 18px; margin: 0; letter-spacing: 0.5px; color: #f6c90e; }
    .stats {
      display: flex;
      gap: 10px;
      font-size: 13px;
      font-weight: 700;
    }
    .badge {
      background: #1c2541;
      border: 1px solid #3a506b;
      padding: 5px 10px;
      border-radius: 10px;
    }
    .badge span { color: #5bc0be; }

    .pitch {
      flex: 1;
      background: radial-gradient(circle at center, #1e6f3d 0%, #14532d 70%, #0f3d20 100%);
      border: 2px solid rgba(255,255,255,0.2);
      border-radius: 16px;
      padding: 12px 6px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
      overflow: hidden;
      min-height: 460px;
    }
    .pitch::before {
      content: "";
      position: absolute;
      top: 50%; left: 0; right: 0;
      height: 1px;
      background: rgba(255,255,255,0.18);
    }
    .row {
      display: flex;
      justify-content: space-evenly;
      align-items: center;
      z-index: 1;
      gap: 6px;
    }
    .slot {
      width: 78px;
      height: 98px;
      border-radius: 10px;
      border: 2px dashed rgba(255,255,255,0.45);
      background: rgba(0,0,0,0.28);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: transform 0.12s;
      text-align: center;
      padding: 4px;
    }
    .slot:active { transform: scale(0.94); }
    .slot.filled { border-style: solid; border-width: 2px; }
    .slot .pos-label { font-size: 11px; font-weight: 800; opacity: 0.85; }
    .slot .plus { font-size: 24px; line-height: 1; margin-top: 2px; opacity: 0.7; }

    /* Style kart */
    .tier-gold {
      background: linear-gradient(145deg, #f7d774, #c59b27);
      border-color: #fff2b2;
      color: #1f1600;
    }
    .tier-special {
      background: linear-gradient(145deg, #1d4ed8, #7e22ce);
      border-color: #60a5fa;
      color: #ffffff;
    }
    .tier-icon {
      background: linear-gradient(145deg, #f8fafc, #d4af37);
      border-color: #ffffff;
      color: #1e293b;
      box-shadow: 0 0 12px rgba(255, 223, 100, 0.6);
    }

    .card-ovr { font-size: 19px; font-weight: 900; line-height: 1; }
    .card-name {
      font-size: 10.5px; font-weight: 800; margin-top: 4px;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 70px;
    }
    .card-meta { font-size: 9px; font-weight: 700; opacity: 0.85; margin-top: 2px; }

    .controls {
      display: flex;
      gap: 10px;
      margin: 12px 0 8px;
    }
    button {
      flex: 1;
      padding: 14px;
      border: none;
      border-radius: 12px;
      font-size: 15px;
      font-weight: 800;
      cursor: pointer;
    }
    .btn-sim { background: #22c55e; color: #052e16; }
    .btn-sim:disabled { background: #334155; color: #94a3b8; cursor: not-allowed; }
    .btn-reset { flex: 0.45; background: #ef4444; color: #fff; }

    /* Modal wyboru zawodnika i wyników */
    .modal-bg {
      position: fixed; inset: 0;
      background: rgba(5, 10, 24, 0.86);
      display: none;
      align-items: flex-end;
      justify-content: center;
      z-index: 100;
      padding: 12px;
    }
    .modal-bg.open { display: flex; }
    .modal {
      width: 100%; max-width: 440px;
      background: #1c2541;
      border-radius: 20px;
      padding: 18px 14px 24px;
      border: 1px solid #3a506b;
      max-height: 85dvh;
      overflow-y: auto;
    }
    .modal h2 { margin: 0 0 14px; font-size: 17px; text-align: center; color: #f6c90e; }
    .picks-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
    }
    .pick-card {
      padding: 14px 10px;
      border-radius: 14px;
      text-align: center;
      cursor: pointer;
      border: 2px solid transparent;
    }
    .pick-card:active { transform: scale(0.96); }
    .pick-ovr { font-size: 28px; font-weight: 900; }
    .pick-name { font-size: 14px; font-weight: 800; margin-top: 4px; }
    .pick-info { font-size: 11px; font-weight: 700; margin-top: 4px; opacity: 0.85; }

    .match-box {
      background: #0b132b;
      border-radius: 12px;
      padding: 10px 12px;
      margin-bottom: 8px;
      border-left: 4px solid #22c55e;
    }
    .match-box.loss { border-left-color: #ef4444; }
    .match-round { font-size: 11px; color: #94a3b8; text-transform: uppercase; font-weight: 700; }
    .match-score { font-size: 16px; font-weight: 800; margin: 3px 0; }
    .match-scorers { font-size: 12px; color: #cbd5e1; }
    .close-btn { width: 100%; margin-top: 12px; background: #3b82f6; color: #fff; }
  </style>
</head>
<body>
  <header>
    <h1>⚽ FUT DRAFT</h1>
    <div class="stats">
      <div class="badge">OVR: <span id="stat-ovr">0</span></div>
      <div class="badge">ZGR: <span id="stat-chem">0</span></div>
    </div>
  </header>

  <div class="pitch">
    <div class="row">
      <div class="slot" data-slot="0" data-pos="LW" onclick="openPicker(0, 'LW')"><div class="pos-label">LW</div><div class="plus">+</div></div>
      <div class="slot" data-slot="1" data-pos="ST" onclick="openPicker(1, 'ST')"><div class="pos-label">ST</div><div class="plus">+</div></div>
      <div class="slot" data-slot="2" data-pos="RW" onclick="openPicker(2, 'RW')"><div class="pos-label">RW</div><div class="plus">+</div></div>
    </div>
    <div class="row">
      <div class="slot" data-slot="3" data-pos="CM" onclick="openPicker(3, 'CM')"><div class="pos-label">CM</div><div class="plus">+</div></div>
      <div class="slot" data-slot="4" data-pos="CM" onclick="openPicker(4, 'CM')"><div class="pos-label">CM</div><div class="plus">+</div></div>
      <div class="slot" data-slot="5" data-pos="CM" onclick="openPicker(5, 'CM')"><div class="pos-label">CM</div><div class="plus">+</div></div>
    </div>
    <div class="row">
      <div class="slot" data-slot="6" data-pos="LB" onclick="openPicker(6, 'LB')"><div class="pos-label">LB</div><div class="plus">+</div></div>
      <div class="slot" data-slot="7" data-pos="CB" onclick="openPicker(7, 'CB')"><div class="pos-label">CB</div><div class="plus">+</div></div>
      <div class="slot" data-slot="8" data-pos="CB" onclick="openPicker(8, 'CB')"><div class="pos-label">CB</div><div class="plus">+</div></div>
      <div class="slot" data-slot="9" data-pos="RB" onclick="openPicker(9, 'RB')"><div class="pos-label">RB</div><div class="plus">+</div></div>
    </div>
    <div class="row">
      <div class="slot" data-slot="10" data-pos="GK" onclick="openPicker(10, 'GK')"><div class="pos-label">GK</div><div class="plus">+</div></div>
    </div>
  </div>

  <div class="controls">
    <button class="btn-sim" id="sim-btn" disabled onclick="simulateTournament()">Graj Turniej (0/11)</button>
    <button class="btn-reset" onclick="resetDraft()">Reset</button>
  </div>

  <!-- Modal wyboru -->
  <div class="modal-bg" id="picker-modal" onclick="if(event.target===this) closeModals()">
    <div class="modal">
      <h2 id="picker-title">Wybierz zawodnika</h2>
      <div class="picks-grid" id="picks-grid"></div>
    </div>
  </div>

  <!-- Modal wyników turnieju -->
  <div class="modal-bg" id="result-modal">
    <div class="modal">
      <h2 id="result-title">Wyniki Turnieju</h2>
      <div id="result-body"></div>
      <button class="close-btn" onclick="closeModals()">Zamknij</button>
    </div>
  </div>

  <script>
    const squad = {};
    let currentSlot = null;

    function getUsedIds() {
      return Object.values(squad).map(p => p.id);
    }

    async function openPicker(slotIdx, pos) {
      if (squad[slotIdx]) return; // Już wybrany
      currentSlot = slotIdx;
      const res = await fetch('/api/options', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ pos, exclude: getUsedIds() })
      });
      const options = await res.json();

      document.getElementById('picker-title').innerText = `Wybierz na pozycję: ${pos}`;
      const grid = document.getElementById('picks-grid');
      grid.innerHTML = '';

      options.forEach(p => {
        const div = document.createElement('div');
        div.className = `pick-card tier-${p.tier}`;
        div.innerHTML = `
          <div class="pick-ovr">${p.ovr}</div>
          <div class="pick-name">${p.name}</div>
          <div class="pick-info">${p.nat} • ${p.league}</div>
        `;
        div.onclick = () => selectPlayer(slotIdx, p);
        grid.appendChild(div);
      });

      document.getElementById('picker-modal').classList.add('open');
    }

    function selectPlayer(slotIdx, player) {
      squad[slotIdx] = player;
      const el = document.querySelector(`.slot[data-slot="${slotIdx}"]`);
      el.className = `slot filled tier-${player.tier}`;
      el.innerHTML = `
        <div class="card-ovr">${player.ovr}</div>
        <div class="card-name">${player.name}</div>
        <div class="card-meta">${player.nat} | ${player.league}</div>
      `;
      closeModals();
      updateStats();
    }

    function calcStats() {
      const players = Object.values(squad);
      if (players.length === 0) return { ovr: 0, chem: 0 };

      const ovr = Math.round(players.reduce((s, p) => s + p.ovr, 0) / players.length);

      // Zgranie: baza + bonusy za ligi, narodowości i Ikony
      let chem = players.length * 4;
      const leagues = {};
      const nats = {};
      players.forEach(p => {
        if (p.league === 'ICON') {
          chem += 6;
        } else {
          leagues[p.league] = (leagues[p.league] || 0) + 1;
        }
        nats[p.nat] = (nats[p.nat] || 0) + 1;
      });
      Object.values(leagues).forEach(c => { if (c > 1) chem += (c - 1) * 5; });
      Object.values(nats).forEach(c => { if (c > 1) chem += (c - 1) * 4; });

      return { ovr, chem: Math.min(100, chem) };
    }

    function updateStats() {
      const count = Object.keys(squad).length;
      const { ovr, chem } = calcStats();
      document.getElementById('stat-ovr').innerText = ovr;
      document.getElementById('stat-chem').innerText = chem;

      const btn = document.getElementById('sim-btn');
      if (count === 11) {
        btn.disabled = false;
        btn.innerText = '🏆 Graj Turniej!';
      } else {
        btn.disabled = true;
        btn.innerText = `Graj Turniej (${count}/11)`;
      }
    }

    async function simulateTournament() {
      const { ovr, chem } = calcStats();
      const res = await fetch('/api/simulate', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ squad: Object.values(squad), ovr, chem })
      });
      const data = await res.json();

      document.getElementById('result-title').innerText = data.won_cup
        ? '🏆 WYGRAŁEŚ DRAFT!'
        : `Odpadłeś w: ${data.eliminated_round}`;

      const body = document.getElementById('result-body');
      body.innerHTML = data.matches.map(m => `
        <div class="match-box ${m.won ? '' : 'loss'}">
          <div class="match-round">${m.round} (Rywal OVR ${m.opp_ovr})</div>
          <div class="match-score">Ty ${m.my_goals} : ${m.opp_goals} ${m.opponent} ${m.penalties ? '(' + m.penalties + ')' : ''}</div>
          <div class="match-scorers">${m.scorers.length ? '⚽ ' + m.scorers.join(', ') : 'Brak bramek Twojej drużyny'}</div>
        </div>
      `).join('');

      document.getElementById('result-modal').classList.add('open');
    }

    function closeModals() {
      document.getElementById('picker-modal').classList.remove('open');
      document.getElementById('result-modal').classList.remove('open');
    }

    function resetDraft() {
      Object.keys(squad).forEach(k => delete squad[k]);
      document.querySelectorAll('.slot').forEach(el => {
        const pos = el.dataset.pos;
        el.className = 'slot';
        el.innerHTML = `<div class="pos-label">${pos}</div><div class="plus">+</div>`;
      });
      updateStats();
    }
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/api/options", methods=["POST"])
def get_options():
    data = request.get_json()
    pos = data.get("pos")
    exclude = set(data.get("exclude", []))
    pool = [p for p in PLAYERS if p["pos"] == pos and p["id"] not in exclude]
    choices = random.sample(pool, min(4, len(pool)))
    return jsonify(choices)


@app.route("/api/simulate", methods=["POST"])
def simulate():
    data = request.get_json()
    squad = data.get("squad", [])
    ovr = data.get("ovr", 80)
    chem = data.get("chem", 50)

    rounds = [
        ("1/8 Finału", "Ajax Draft XI", 82),
        ("Ćwierćfinał", "Bayern All-Stars", 85),
        ("Półfinał", "Premier League XI", 88),
        ("FINAŁ", "World Icons XI", 91),
    ]

    # Siła drużyny gracza na podstawie oceny i zgrania
    team_power = ovr + (chem - 50) * 0.08
    attackers = [p["name"] for p in squad if p["pos"] in ("ST", "LW", "RW", "CM")]
    if not attackers:
        attackers = [p["name"] for p in squad]

    matches = []
    won_cup = True
    eliminated_round = ""

    for round_name, opp_name, opp_ovr in rounds:
        diff = (team_power - opp_ovr) / 6.0
        my_goals = max(0, int(round(random.gauss(1.6 + diff * 0.5, 1.1))))
        opp_goals = max(0, int(round(random.gauss(1.4 - diff * 0.4, 1.0))))
        penalties = ""

        if my_goals > opp_goals:
            won = True
        elif my_goals < opp_goals:
            won = False
        else:
            # Rzuty karne
            won = random.random() < (0.5 + max(-0.2, min(0.2, diff * 0.1)))
            penalties = "karne: 5-4" if won else "karne: 3-4"

        scorers = [random.choice(attackers) for _ in range(my_goals)]
        matches.append({
            "round": round_name,
            "opponent": opp_name,
            "opp_ovr": opp_ovr,
            "my_goals": my_goals,
            "opp_goals": opp_goals,
            "won": won,
            "penalties": penalties,
            "scorers": scorers,
        })

        if not won:
            won_cup = False
            eliminated_round = round_name
            break

    return jsonify({
        "won_cup": won_cup,
        "eliminated_round": eliminated_round,
        "matches": matches,
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
