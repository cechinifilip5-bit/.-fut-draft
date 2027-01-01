import os
from flask import Flask, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <title>HORIZON DRIFT PRO 3D</title>
  <style>
    * { box-sizing: border-box; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; }
    html, body {
      margin: 0; padding: 0; width: 100%; height: 100%;
      overflow: hidden; background: #070913; color: #fff;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      touch-action: none;
    }
    #canvas-container { position: fixed; inset: 0; }

    /* MENU GŁÓWNE / GARAŻ / TUNING */
    .overlay {
      position: fixed; inset: 0; z-index: 50;
      background: linear-gradient(135deg, rgba(8,11,22,0.92) 0%, rgba(18,12,32,0.82) 100%);
      backdrop-filter: blur(8px);
      display: flex; flex-direction: column;
      padding: max(16px, env(safe-area-inset-top)) 18px max(16px, env(safe-area-inset-bottom));
      overflow-y: auto;
    }
    .overlay.hidden { display: none; }
    .top-bar {
      display: flex; justify-content: space-between; align-items: center;
      margin-bottom: 14px;
    }
    .logo { font-size: 22px; font-weight: 900; letter-spacing: 1px; font-style: italic; }
    .logo span { color: #ff2a85; }
    .cash-pill {
      background: rgba(34, 197, 94, 0.2); border: 1px solid #4ade80;
      color: #4ade80; padding: 6px 12px; border-radius: 20px;
      font-weight: 900; font-size: 14px;
    }

    .tabs { display: flex; gap: 8px; margin-bottom: 16px; }
    .tab-btn {
      flex: 1; padding: 11px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.18);
      background: rgba(255,255,255,0.06); color: #cbd5e1;
      font-weight: 800; font-size: 13px; cursor: pointer;
    }
    .tab-btn.active { background: #ff2a85; border-color: #ff2a85; color: #fff; }

    .panel { flex: 1; display: none; flex-direction: column; gap: 10px; }
    .panel.active { display: flex; }

    .card-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(155px, 1fr)); gap: 10px; }
    .item-card {
      background: rgba(255,255,255,0.06); border: 1.5px solid rgba(255,255,255,0.14);
      border-radius: 14px; padding: 12px; display: flex; flex-direction: column; justify-content: space-between;
    }
    .item-card.selected { border-color: #38bdf8; background: rgba(56,189,248,0.14); }
    .item-title { font-size: 15px; font-weight: 900; }
    .item-sub { font-size: 11px; color: #94a3b8; margin: 4px 0 8px; }
    .stat-bar { height: 5px; background: rgba(255,255,255,0.12); border-radius: 4px; overflow: hidden; margin-bottom: 6px; }
    .stat-fill { height: 100%; background: linear-gradient(90deg, #38bdf8, #ff2a85); }

    .action-btn {
      width: 100%; padding: 9px; border: none; border-radius: 10px;
      font-weight: 900; font-size: 12px; cursor: pointer; margin-top: 6px;
      background: #38bdf8; color: #08101c;
    }
    .action-btn.buy { background: #22c55e; color: #052e16; }
    .action-btn.equipped { background: rgba(255,255,255,0.15); color: #fff; }
    .action-btn:disabled { opacity: 0.4; }

    .color-row { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 6px; }
    .swatch {
      width: 34px; height: 34px; border-radius: 50%; border: 2px solid rgba(255,255,255,0.5); cursor: pointer;
    }
    .swatch.active { transform: scale(1.15); border-color: #fff; box-shadow: 0 0 10px #fff; }

    .play-cta {
      margin-top: 14px; padding: 15px; border: none; border-radius: 14px;
      background: linear-gradient(90deg, #ff2a85, #ff6b35);
      color: #fff; font-size: 17px; font-weight: 900; letter-spacing: 1px;
      box-shadow: 0 6px 24px rgba(255,42,133,0.45); cursor: pointer;
    }

    /* HUD W GRZE */
    .hud { pointer-events: none; position: fixed; inset: 0; z-index: 20; }
    .hud.hidden { display: none; }
    .hud-top {
      position: absolute; top: max(10px, env(safe-area-inset-top)); left: 12px; right: 12px;
      display: flex; justify-content: space-between; align-items: flex-start;
    }
    .hud-box {
      background: rgba(8, 12, 24, 0.72); backdrop-filter: blur(6px);
      border-left: 3px solid #ff2a85; padding: 6px 12px; border-radius: 8px;
    }
    .hud-lbl { font-size: 9px; color: #94a3b8; font-weight: 800; letter-spacing: 0.8px; }
    .hud-val { font-size: 18px; font-weight: 900; font-variant-numeric: tabular-nums; }

    .drift-banner {
      text-align: center; opacity: 0; transform: translateY(-6px) scale(0.92);
      transition: all 0.15s;
    }
    .drift-banner.active { opacity: 1; transform: translateY(0) scale(1); }
    .drift-num { font-size: 26px; font-weight: 900; color: #facc15; text-shadow: 0 0 12px rgba(250,204,21,0.75); }
    .drift-tag {
      display: inline-block; background: #ff2a85; padding: 2px 8px; border-radius: 6px;
      font-size: 11px; font-weight: 900;
    }

    .top-btns { display: flex; gap: 6px; pointer-events: auto; }
    .mini-btn {
      background: rgba(8, 12, 24, 0.78); color: #fff;
      border: 1px solid rgba(255,255,255,0.22); border-radius: 10px;
      padding: 8px 10px; font-size: 12px; font-weight: 800;
    }

    /* MINIMAPA */
    #minimap {
      position: absolute; top: 68px; left: 12px;
      width: 96px; height: 96px; border-radius: 50%;
      background: rgba(8, 12, 24, 0.72); border: 2px solid rgba(255,255,255,0.22);
    }

    /* PRĘDKOŚCIOMIERZ + OBROTOMIERZ */
    .dash {
      position: absolute; bottom: 118px; right: 14px;
      background: rgba(8, 12, 24, 0.76); backdrop-filter: blur(6px);
      border-right: 3px solid #38bdf8; padding: 6px 12px; border-radius: 10px;
      text-align: right; min-width: 110px;
    }
    .speed-big { font-size: 28px; font-weight: 900; line-height: 1; font-variant-numeric: tabular-nums; }
    .gear-row { font-size: 10px; color: #38bdf8; font-weight: 800; margin-top: 2px; }
    .rpm-bar { width: 100%; height: 5px; background: rgba(255,255,255,0.15); border-radius: 3px; margin-top: 5px; overflow: hidden; }
    .rpm-fill { height: 100%; width: 0%; background: linear-gradient(90deg, #22c55e, #facc15, #ef4444); }
    .nitro-bar { width: 100%; height: 4px; background: rgba(255,255,255,0.15); border-radius: 3px; margin-top: 4px; overflow: hidden; }
    .nitro-fill { height: 100%; width: 100%; background: #38bdf8; }

    /* STEROWANIE DOTYKOWE */
    .controls {
      position: absolute; bottom: max(12px, env(safe-area-inset-bottom)); left: 12px; right: 12px;
      display: flex; justify-content: space-between; align-items: flex-end;
    }
    .ctrl-grp { display: flex; gap: 8px; pointer-events: auto; align-items: flex-end; }
    .tbtn {
      width: 66px; height: 66px; border-radius: 18px;
      background: rgba(255,255,255,0.13); border: 2px solid rgba(255,255,255,0.28);
      color: #fff; font-size: 22px; font-weight: 900;
      display: flex; align-items: center; justify-content: center;
      backdrop-filter: blur(5px);
    }
    .tbtn.active { background: rgba(255,255,255,0.38); transform: scale(0.93); }
    .tbtn-gas { height: 82px; background: rgba(34,197,94,0.32); border-color: #4ade80; font-size: 13px; }
    .tbtn-brk { height: 60px; width: 58px; background: rgba(239,68,68,0.32); border-color: #f87171; font-size: 11px; }
    .tbtn-hb { width: 68px; height: 60px; background: rgba(255,42,133,0.35); border-color: #ff2a85; font-size: 11px; text-align: center; }
    .tbtn-nos { width: 58px; height: 60px; background: rgba(56,189,248,0.35); border-color: #38bdf8; font-size: 12px; }
  </style>
</head>
<body>
  <div id="canvas-container"></div>

  <!-- MENU / GARAŻ / TUNING -->
  <div class="overlay" id="menu-overlay">
    <div class="top-bar">
      <div class="logo">HORIZON <span>DRIFT PRO</span></div>
      <div class="cash-pill" id="menu-cash">$0</div>
    </div>

    <div class="tabs">
      <button class="tab-btn active" onclick="switchTab('garage', this)">🏎️ GARAŻ</button>
      <button class="tab-btn" onclick="switchTab('tuning', this)">🔧 TUNING</button>
    </div>

    <div class="panel active" id="tab-garage">
      <div class="card-grid" id="cars-grid"></div>
    </div>

    <div class="panel" id="tab-tuning">
      <div class="card-grid" id="tuning-grid"></div>
      <div class="item-card">
        <div class="item-title">🎨 Lakier nadwozia</div>
        <div class="color-row" id="paint-colors"></div>
      </div>
    </div>

    <button class="play-cta" onclick="startGame()">▶ JEDŹ NA TOR (DŹWIĘK ON)</button>
  </div>

  <!-- HUD W GRZE -->
  <div class="hud hidden" id="game-hud">
    <div class="hud-top">
      <div class="hud-box">
        <div class="hud-lbl">KASA / REKORD</div>
        <div class="hud-val" id="hud-cash">$0</div>
      </div>

      <div class="drift-banner" id="drift-banner">
        <div class="drift-num" id="live-pts">+0</div>
        <div class="drift-tag" id="live-mult">DRIFT x1</div>
      </div>

      <div class="top-btns">
        <button class="mini-btn" onclick="toggleCamera()">📷</button>
        <button class="mini-btn" onclick="toggleSound()" id="snd-btn">🔊</button>
        <button class="mini-btn" onclick="openMenu()">⚙ MENU</button>
      </div>
    </div>

    <canvas id="minimap" width="96" height="96"></canvas>

    <div class="dash">
      <div class="speed-big" id="speed-val">0</div>
      <div class="gear-row">KM/H • BIEG <span id="gear-val">1</span></div>
      <div class="rpm-bar"><div class="rpm-fill" id="rpm-fill"></div></div>
      <div class="nitro-bar"><div class="nitro-fill" id="nitro-fill"></div></div>
    </div>

    <div class="controls">
      <div class="ctrl-grp">
        <div class="tbtn" id="btn-left">◀</div>
        <div class="tbtn" id="btn-right">▶</div>
      </div>
      <div class="ctrl-grp">
        <div class="tbtn tbtn-nos" id="btn-nitro">NOS</div>
        <div class="tbtn tbtn-hb" id="btn-hb">RĘCZNY</div>
        <div class="tbtn tbtn-brk" id="btn-brk">HAM</div>
        <div class="tbtn tbtn-gas" id="btn-gas">GAZ</div>
      </div>
    </div>
  </div>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <script>
    // --- DANE AUT I ZAPIS W PAMIĘCI TELEFONU ---
    const CARS = [
      { id: 's15', name: 'Silvia S15 Spec-R', desc: 'Lekka legenda JDM', price: 0, power: 36, maxSpd: 56, drift: 1.0, len: 4.3, wid: 1.92, col: '#ff1e56' },
      { id: 'e46', name: 'BMW M3 E46 GTR', desc: 'Idealny balans do driftu', price: 6000, power: 41, maxSpd: 62, drift: 1.12, len: 4.4, wid: 1.98, col: '#2563eb' },
      { id: 'supra', name: 'Supra MK4 2JZ', desc: 'Potwór z ogromnym turbo', price: 15000, power: 47, maxSpd: 68, drift: 1.2, len: 4.45, wid: 2.02, col: '#f97316' },
      { id: 'gtr', name: 'Nissan GT-R R35', desc: 'Król ulicy i prędkości', price: 30000, power: 54, maxSpd: 75, drift: 1.28, len: 4.6, wid: 2.08, col: '#e2e8f0' }
    ];

    const PAINTS = ['#ff1e56', '#2563eb', '#f97316', '#22c55e', '#facc15', '#a855f7', '#e2e8f0', '#18181b'];

    let save = JSON.parse(localStorage.getItem('horizon_drift_save_v1') || 'null') || {
      cash: 1500,
      owned: ['s15'],
      selected: 's15',
      paint: '#ff1e56',
      upgrades: { engine: 1, turbo: 1, drift: 1, nitro: 1 }
    };
    function persist() { localStorage.setItem('horizon_drift_save_v1', JSON.stringify(save)); }

    // --- SILNIK DŹWIĘKOWY (WEB AUDIO API) ---
    let audioCtx = null, engineOsc = null, engineOsc2 = null, engineGain = null;
    let screechGain = null, screechFilter = null, soundEnabled = true;

    function initAudio() {
      if (audioCtx) {
        if (audioCtx.state === 'suspended') audioCtx.resume();
        return;
      }
      const AC = window.AudioContext || window.webkitAudioContext;
      audioCtx = new AC();

      // Silnik (dwa oscylatory dla mięsistego brzmienia)
      engineOsc = audioCtx.createOscillator();
      engineOsc2 = audioCtx.createOscillator();
      const engFilter = audioCtx.createBiquadFilter();
      engineGain = audioCtx.createGain();

      engineOsc.type = 'sawtooth';
      engineOsc2.type = 'triangle';
      engFilter.type = 'lowpass';
      engFilter.frequency.value = 380;
      engineGain.gain.value = 0.0;

      engineOsc.connect(engFilter);
      engineOsc2.connect(engFilter);
      engFilter.connect(engineGain);
      engineGain.connect(audioCtx.destination);
      engineOsc.start();
      engineOsc2.start();

      // Pisk opon (filtrowany szum biały)
      const bufSize = audioCtx.sampleRate * 2;
      const noiseBuf = audioCtx.createBuffer(1, bufSize, audioCtx.sampleRate);
      const out = noiseBuf.getChannelData(0);
      for (let i = 0; i < bufSize; i++) out[i] = Math.random() * 2 - 1;

      const noise = audioCtx.createBufferSource();
      noise.buffer = noiseBuf;
      noise.loop = true;

      screechFilter = audioCtx.createBiquadFilter();
      screechFilter.type = 'bandpass';
      screechFilter.frequency.value = 1350;
      screechFilter.Q.value = 6.5;

      screechGain = audioCtx.createGain();
      screechGain.gain.value = 0.0;

      noise.connect(screechFilter);
      screechFilter.connect(screechGain);
      screechGain.connect(audioCtx.destination);
      noise.start();
    }

    function toggleSound() {
      soundEnabled = !soundEnabled;
      document.getElementById('snd-btn').innerText = soundEnabled ? '🔊' : '🔇';
      if (!soundEnabled && engineGain) {
        engineGain.gain.value = 0;
        screechGain.gain.value = 0;
      }
    }

    // --- SCENA 3D (THREE.JS) ---
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x1b1630);
    scene.fog = new THREE.FogExp2(0x1b1630, 0.0032);

    const camera = new THREE.PerspectiveCamera(64, window.innerWidth / window.innerHeight, 0.1, 600);
    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    document.getElementById('canvas-container').appendChild(renderer.domElement);

    // Oświetlenie Golden Hour / Zachód słońca (Forza vibe)
    const hemiLight = new THREE.HemisphereLight(0xffb4a2, 0x1e293b, 0.75);
    scene.add(hemiLight);

    const sunLight = new THREE.DirectionalLight(0xff9e6d, 1.45);
    sunLight.position.set(120, 140, 80);
    sunLight.castShadow = true;
    sunLight.shadow.mapSize.width = 1024;
    sunLight.shadow.mapSize.height = 1024;
    sunLight.shadow.camera.near = 20;
    sunLight.shadow.camera.far = 360;
    const d = 140;
    sunLight.shadow.camera.left = -d; sunLight.shadow.camera.right = d;
    sunLight.shadow.camera.top = d; sunLight.shadow.camera.bottom = -d;
    scene.add(sunLight);

    // Proceduralna tekstura asfaltu
    function makeAsphaltTexture() {
      const c = document.createElement('canvas');
      c.width = 256; c.height = 256;
      const ctx = c.getContext('2d');
      ctx.fillStyle = '#23262e';
      ctx.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 4500; i++) {
        const v = 26 + Math.floor(Math.random() * 24);
        ctx.fillStyle = `rgb(${v},${v},${v+4})`;
        ctx.fillRect(Math.random()*256, Math.random()*256, 2, 2);
      }
      const tex = new THREE.CanvasTexture(c);
      tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(90, 90);
      return tex;
    }

    const ground = new THREE.Mesh(
      new THREE.PlaneGeometry(800, 800),
      new THREE.MeshStandardMaterial({ map: makeAsphaltTexture(), roughness: 0.88, metalness: 0.08 })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    scene.add(ground);

    // --- DUŻA MAPA: RONDO, ZAKRĘTY, HALE, DRZEWA, LATARNIE ---
    const obstacles = []; // dla minimapy
    function buildMap() {
      // Malowane linie na asfalcie (duży tor owalny + rondo w środku)
      const ringGeo = new THREE.RingGeometry(24, 25.5, 48);
      const lineMat = new THREE.MeshBasicMaterial({ color: 0xf8fafc, side: THREE.DoubleSide });
      const r1 = new THREE.Mesh(ringGeo, lineMat);
      r1.rotation.x = -Math.PI / 2; r1.position.y = 0.03;
      scene.add(r1);

      const outerRing = new THREE.Mesh(new THREE.RingGeometry(118, 120, 72), new THREE.MeshBasicMaterial({ color: 0xff2a85, side: THREE.DoubleSide }));
      outerRing.rotation.x = -Math.PI / 2; outerRing.position.y = 0.03;
      scene.add(outerRing);

      // Centralny monument ronda
      const centerBase = new THREE.Mesh(new THREE.CylinderGeometry(10, 12, 1.5, 24), new THREE.MeshStandardMaterial({ color: 0x334155 }));
      centerBase.position.y = 0.75; centerBase.receiveShadow = true; centerBase.castShadow = true;
      scene.add(centerBase);

      // Neonowe bramki driftowe (Drift Zones)
      const archMat = new THREE.MeshStandardMaterial({ color: 0xff2a85, emissive: 0xff2a85, emissiveIntensity: 0.6 });
      [[0, 75, 0], [0, -75, 0], [95, 0, Math.PI/2], [-95, 0, Math.PI/2]].forEach(([x, z, rot]) => {
        const g = new THREE.Group();
        const p1 = new THREE.Mesh(new THREE.BoxGeometry(1, 9, 1), archMat); p1.position.set(-12, 4.5, 0);
        const p2 = new THREE.Mesh(new THREE.BoxGeometry(1, 9, 1), archMat); p2.position.set(12, 4.5, 0);
        const top = new THREE.Mesh(new THREE.BoxGeometry(25, 1.2, 1.2), archMat); top.position.set(0, 9, 0);
        g.add(p1, p2, top);
        g.position.set(x, 0, z); g.rotation.y = rot;
        scene.add(g);
      });

      // Kontenery i budynki festiwalowe w tle
      const bColors = [0x1e293b, 0x334155, 0x0f172a, 0x3b0764];
      for (let i = 0; i < 28; i++) {
        const a = (i / 28) * Math.PI * 2;
        const dist = 148 + (i % 3) * 26;
        const w = 14 + (i % 4) * 6, h = 10 + (i % 5) * 8, l = 14 + (i % 3) * 6;
        const b = new THREE.Mesh(
          new THREE.BoxGeometry(w, h, l),
          new THREE.MeshStandardMaterial({ color: bColors[i % bColors.length], roughness: 0.7 })
        );
        b.position.set(Math.cos(a) * dist, h / 2, Math.sin(a) * dist);
        b.castShadow = true; b.receiveShadow = true;
        scene.add(b);
      }

      // Drzewa i latarnie wokół toru
      const trunkMat = new THREE.MeshStandardMaterial({ color: 0x451a03 });
      const leafMat = new THREE.MeshStandardMaterial({ color: 0x166534 });
      const lampMat = new THREE.MeshBasicMaterial({ color: 0xfef08a });
      for (let i = 0; i < 40; i++) {
        const a = (i / 40) * Math.PI * 2;
        const r = 132;
        const tx = Math.cos(a) * r, tz = Math.sin(a) * r;
        const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.5, 4, 6), trunkMat);
        trunk.position.set(tx, 2, tz);
        const crown = new THREE.Mesh(new THREE.ConeGeometry(2.8, 7, 7), leafMat);
        crown.position.set(tx, 6.5, tz); crown.castShadow = true;
        scene.add(trunk, crown);

        if (i % 2 === 0) {
          const lx = Math.cos(a) * 114, lz = Math.sin(a) * 114;
          const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.2, 10, 6), new THREE.MeshStandardMaterial({ color: 0x64748b }));
          pole.position.set(lx, 5, lz);
          const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.45, 8, 8), lampMat);
          bulb.position.set(lx, 10, lz);
          scene.add(pole, bulb);
        }
      }
    }
    buildMap();

    // --- SZCZEGÓŁOWY MODEL AUTA 3D ---
    const carGroup = new THREE.Group();
    scene.add(carGroup);
    let bodyMesh, tailLightMat, flameL, flameR, wheels = [];

    function buildCarMesh() {
      while (carGroup.children.length) carGroup.remove(carGroup.children[0]);
      wheels = [];
      const spec = CARS.find(c => c.id === save.selected) || CARS[0];

      const paintMat = new THREE.MeshStandardMaterial({
        color: save.paint, metalness: 0.72, roughness: 0.2
      });
      const darkMat = new THREE.MeshStandardMaterial({ color: 0x111827, metalness: 0.85, roughness: 0.15 });
      const rimMat = new THREE.MeshStandardMaterial({ color: 0xe2e8f0, metalness: 0.9, roughness: 0.2 });

      // Dolna bryła + maska
      bodyMesh = new THREE.Group();
      const chassis = new THREE.Mesh(new THREE.BoxGeometry(spec.wid, 0.58, spec.len), paintMat);
      chassis.position.y = 0.62; chassis.castShadow = true;
      bodyMesh.add(chassis);

      // Kabina (zwężona ku górze)
      const cabin = new THREE.Mesh(new THREE.BoxGeometry(spec.wid * 0.82, 0.52, spec.len * 0.48), darkMat);
      cabin.position.set(0, 1.12, -0.22); cabin.castShadow = true;
      bodyMesh.add(cabin);

      // Spojler sportowy
      const wing = new THREE.Mesh(new THREE.BoxGeometry(spec.wid * 1.05, 0.08, 0.4), darkMat);
      wing.position.set(0, 1.24, -spec.len * 0.45);
      bodyMesh.add(wing);

      // Światła przednie i tylne (stop)
      const headMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
      tailLightMat = new THREE.MeshBasicMaterial({ color: 0xaa0022 });
      [-spec.wid*0.32, spec.wid*0.32].forEach(x => {
        const hl = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.16, 0.1), headMat);
        hl.position.set(x, 0.7, spec.len / 2);
        bodyMesh.add(hl);
        const tl = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.16, 0.1), tailLightMat);
        tl.position.set(x, 0.74, -spec.len / 2);
        bodyMesh.add(tl);
      });

      // Płomienie z wydechu (NITRO)
      const flameGeo = new THREE.ConeGeometry(0.18, 1.1, 8);
      flameGeo.rotateX(-Math.PI / 2);
      const flameMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.9 });
      flameL = new THREE.Mesh(flameGeo, flameMat); flameL.position.set(-0.45, 0.42, -spec.len/2 - 0.55); flameL.visible = false;
      flameR = new THREE.Mesh(flameGeo, flameMat); flameR.position.set(0.45, 0.42, -spec.len/2 - 0.55); flameR.visible = false;
      bodyMesh.add(flameL, flameR);

      carGroup.add(bodyMesh);

      // Koła z felgami
      const tireGeo = new THREE.CylinderGeometry(0.42, 0.42, 0.34, 18); tireGeo.rotateZ(Math.PI / 2);
      const rimGeo = new THREE.CylinderGeometry(0.25, 0.25, 0.36, 12); rimGeo.rotateZ(Math.PI / 2);
      const tireMat = new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.95 });

      [[-spec.wid/2, 0.42, spec.len*0.32], [spec.wid/2, 0.42, spec.len*0.32],
       [-spec.wid/2, 0.42, -spec.len*0.32], [spec.wid/2, 0.42, -spec.len*0.32]].forEach(p => {
        const wg = new THREE.Group();
        wg.add(new THREE.Mesh(tireGeo, tireMat), new THREE.Mesh(rimGeo, rimMat));
        wg.position.set(...p);
        carGroup.add(wg);
        wheels.push(wg);
      });
    }
    buildCarMesh();

    // --- DYM I ŚLADY OPON (SKIDMARKS) ---
    const smokes = [], skids = [];
    const smokeGeo = new THREE.SphereGeometry(0.38, 6, 6);
    const skidGeo = new THREE.PlaneGeometry(0.36, 1.1);
    const skidMat = new THREE.MeshBasicMaterial({ color: 0x090a0f, transparent: true, opacity: 0.55, depthWrite: false });

    function addDriftFX(x, z, ang) {
      // Dym
      const sm = new THREE.Mesh(smokeGeo, new THREE.MeshBasicMaterial({ color: 0xdbeafe, transparent: true, opacity: 0.48 }));
      sm.position.set(x, 0.3, z);
      scene.add(sm);
      smokes.push({ m: sm, life: 1.0 });

      // Ślad opony na asfalcie
      const sk = new THREE.Mesh(skidGeo, skidMat);
      sk.rotation.x = -Math.PI / 2;
      sk.rotation.z = -ang;
      sk.position.set(x, 0.04, z);
      scene.add(sk);
      skids.push(sk);
      if (skids.length > 260) scene.remove(skids.shift());
    }

    // --- STEROWANIE ---
    const inp = { l: false, r: false, g: false, b: false, hb: false, nos: false };
    function bind(id, k) {
      const el = document.getElementById(id);
      const on = e => { e.preventDefault(); inp[k] = true; el.classList.add('active'); };
      const off = e => { e.preventDefault(); inp[k] = false; el.classList.remove('active'); };
      el.addEventListener('touchstart', on, { passive: false });
      el.addEventListener('touchend', off, { passive: false });
      el.addEventListener('touchcancel', off, { passive: false });
      el.addEventListener('mousedown', on); el.addEventListener('mouseup', off); el.addEventListener('mouseleave', off);
    }
    bind('btn-left', 'l'); bind('btn-right', 'r'); bind('btn-gas', 'g');
    bind('btn-brk', 'b'); bind('btn-hb', 'hb'); bind('btn-nitro', 'nos');

    window.addEventListener('keydown', e => {
      if (e.key === 'a' || e.key === 'ArrowLeft') inp.l = true;
      if (e.key === 'd' || e.key === 'ArrowRight') inp.r = true;
      if (e.key === 'w' || e.key === 'ArrowUp') inp.g = true;
      if (e.key === 's' || e.key === 'ArrowDown') inp.b = true;
      if (e.key === ' ') inp.hb = true;
      if (e.key === 'Shift') inp.nos = true;
    });
    window.addEventListener('keyup', e => {
      if (e.key === 'a' || e.key === 'ArrowLeft') inp.l = false;
      if (e.key === 'd' || e.key === 'ArrowRight') inp.r = false;
      if (e.key === 'w' || e.key === 'ArrowUp') inp.g = false;
      if (e.key === 's' || e.key === 'ArrowDown') inp.b = false;
      if (e.key === ' ') inp.hb = false;
      if (e.key === 'Shift') inp.nos = false;
    });

    // --- UI MENU / GARAŻ / TUNING ---
    function switchTab(name, btn) {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById('tab-' + name).classList.add('active');
    }

    function renderMenu() {
      document.getElementById('menu-cash').innerText = '$' + save.cash.toLocaleString('pl-PL');
      document.getElementById('hud-cash').innerText = '$' + save.cash.toLocaleString('pl-PL');

      // Garaż
      const cg = document.getElementById('cars-grid');
      cg.innerHTML = '';
      CARS.forEach(c => {
        const owned = save.owned.includes(c.id);
        const sel = save.selected === c.id;
        const div = document.createElement('div');
        div.className = 'item-card' + (sel ? ' selected' : '');
        div.innerHTML = `
          <div>
            <div class="item-title">${c.name}</div>
            <div class="item-sub">${c.desc}</div>
            <div class="stat-bar"><div class="stat-fill" style="width:${(c.power/56)*100}%"></div></div>
          </div>
          <button class="action-btn ${sel ? 'equipped' : (owned ? '' : 'buy')}"
            ${(!owned && save.cash < c.price) ? 'disabled' : ''}
            onclick="pickCar('${c.id}')">
            ${sel ? 'WYBRANE' : (owned ? 'WYBIERZ' : 'KUP $' + c.price.toLocaleString('pl-PL'))}
          </button>
        `;
        cg.appendChild(div);
      });

      // Tuning
      const upgList = [
        { k: 'engine', name: '🔥 Silnik', desc: 'Mocniejsze przyspieszenie' },
        { k: 'turbo', name: '💨 Turbo', desc: 'Wyższa prędkość maks.' },
        { k: 'drift', name: '🛞 Kąt skrętu', desc: 'Lepsza kontrola w drifcie' },
        { k: 'nitro', name: '⚡ Butla NOS', desc: 'Szybsze ładowanie nitro' }
      ];
      const tg = document.getElementById('tuning-grid');
      tg.innerHTML = '';
      upgList.forEach(u => {
        const lvl = save.upgrades[u.k];
        const cost = lvl * 2500;
        const max = lvl >= 5;
        const div = document.createElement('div');
        div.className = 'item-card';
        div.innerHTML = `
          <div>
            <div class="item-title">${u.name} (Poz. ${lvl}/5)</div>
            <div class="item-sub">${u.desc}</div>
            <div class="stat-bar"><div class="stat-fill" style="width:${lvl*20}%"></div></div>
          </div>
          <button class="action-btn buy" ${(max || save.cash < cost) ? 'disabled' : ''} onclick="buyUpg('${u.k}')">
            ${max ? 'MAKSYMALNY' : 'ULEPSZ $' + cost.toLocaleString('pl-PL')}
          </button>
        `;
        tg.appendChild(div);
      });

      // Lakiery
      const pc = document.getElementById('paint-colors');
      pc.innerHTML = '';
      PAINTS.forEach(col => {
        const s = document.createElement('div');
        s.className = 'swatch' + (save.paint === col ? ' active' : '');
        s.style.background = col;
        s.onclick = () => { save.paint = col; persist(); buildCarMesh(); renderMenu(); };
        pc.appendChild(s);
      });
    }

    function pickCar(id) {
      const c = CARS.find(x => x.id === id);
      if (!save.owned.includes(id)) {
        if (save.cash < c.price) return;
        save.cash -= c.price;
        save.owned.push(id);
      }
      save.selected = id;
      save.paint = c.col;
      persist();
      buildCarMesh();
      renderMenu();
    }

    function buyUpg(k) {
      const cost = save.upgrades[k] * 2500;
      if (save.upgrades[k] >= 5 || save.cash < cost) return;
      save.cash -= cost;
      save.upgrades[k]++;
      persist();
      renderMenu();
    }

    let inGame = false;
    function startGame() {
      initAudio();
      inGame = true;
      document.getElementById('menu-overlay').classList.add('hidden');
      document.getElementById('game-hud').classList.remove('hidden');
    }
    function openMenu() {
      inGame = false;
      if (engineGain) { engineGain.gain.value = 0; screechGain.gain.value = 0; }
      renderMenu();
      document.getElementById('menu-overlay').classList.remove('hidden');
      document.getElementById('game-hud').classList.add('hidden');
    }

    // --- FIZYKA DRIFTU I PĘTLA GRY ---
    let carX = 0, carZ = 62, angle = Math.PI / 2;
    let vx = 0, vz = 0, angVel = 0;
    let nitro = 100, currentDrift = 0, driftTimer = 0, camMode = 0;
    function toggleCamera() { camMode = (camMode + 1) % 3; }

    const mmCtx = document.getElementById('minimap').getContext('2d');
    const clock = new THREE.Clock();

    function animate() {
      requestAnimationFrame(animate);
      const dt = Math.min(clock.getDelta(), 0.05);

      if (!inGame) {
        // Efektowny obrót kamery wokół auta w garażu
        const t = performance.now() * 0.0004;
        camera.position.set(carX + Math.sin(t) * 8.5, 3.2, carZ + Math.cos(t) * 8.5);
        camera.lookAt(carX, 0.8, carZ);
        renderer.render(scene, camera);
        return;
      }

      const spec = CARS.find(c => c.id === save.selected) || CARS[0];
      const power = spec.power + save.upgrades.engine * 3.5;
      const maxSpd = spec.maxSpd + save.upgrades.turbo * 4;
      const driftCtrl = spec.drift + save.upgrades.drift * 0.08;

      const fx = Math.sin(angle), fz = Math.cos(angle);
      const rx = Math.cos(angle), rz = -Math.sin(angle);

      let fwd = vx * fx + vz * fz;
      let lat = vx * rx + vz * rz;

      // Nitro
      const usingNos = inp.nos && nitro > 2 && inp.g;
      if (usingNos) {
        fwd += power * 0.9 * dt;
        nitro = Math.max(0, nitro - 32 * dt);
      } else {
        nitro = Math.min(100, nitro + (8 + save.upgrades.nitro * 2.5) * dt);
      }
      flameL.visible = flameR.visible = usingNos;

      if (inp.g) fwd += power * dt;
      if (inp.b) fwd -= 48 * dt;
      tailLightMat.color.setHex(inp.b || inp.hb ? 0xff0033 : 0x660011);

      fwd *= (1 - 0.35 * dt);
      fwd = Math.max(-22, Math.min(usingNos ? maxSpd * 1.25 : maxSpd, fwd));

      // Skręcanie + lekka asysta stabilizacji driftu
      let steer = (inp.l ? 1 : 0) - (inp.r ? 1 : 0);
      const spdFac = Math.min(1, Math.abs(fwd) / 7);
      const turnRate = (inp.hb ? 3.3 : 2.35) * driftCtrl;
      let targetAng = steer * turnRate * spdFac * (fwd >= -0.5 ? 1 : -1);
      // Asysta kontry (zapobiega bączkom)
      if (steer === 0 && Math.abs(lat) > 2) targetAng -= lat * 0.04;

      angVel += (targetAng - angVel) * Math.min(1, dt * 8.5);
      angle += angVel * dt;

      // Przyczepność boczna
      const grip = inp.hb ? 1.05 : (Math.abs(lat) > 8 ? 2.1 : 3.4);
      lat *= Math.max(0, 1 - grip * dt);

      const nfx = Math.sin(angle), nfz = Math.cos(angle);
      const nrx = Math.cos(angle), nrz = -Math.sin(angle);
      vx = nfx * fwd + nrx * lat;
      vz = nfz * fwd + nrz * lat;

      carX = Math.max(-135, Math.min(135, carX + vx * dt));
      carZ = Math.max(-135, Math.min(135, carZ + vz * dt));

      // Aktualizacja modelu
      carGroup.position.set(carX, 0, carZ);
      carGroup.rotation.y = angle;
      bodyMesh.rotation.z = THREE.MathUtils.lerp(bodyMesh.rotation.z, lat * 0.014, dt * 8);
      bodyMesh.rotation.x = THREE.MathUtils.lerp(bodyMesh.rotation.x, (inp.g ? -0.04 : (inp.b ? 0.05 : 0)), dt * 8);
      wheels[0].rotation.y = wheels[1].rotation.y = steer * 0.45;

      // Prędkość, biegi, dźwięk
      const kmh = Math.round(Math.hypot(vx, vz) * 4.2);
      const gear = Math.min(6, Math.max(1, Math.ceil(kmh / 42)));
      const rpm = Math.min(1, ((kmh % 42) / 42) * 0.75 + (inp.g ? 0.25 : 0.1));

      if (soundEnabled && audioCtx && engineGain) {
        const baseFreq = 52 + rpm * 135 + gear * 12 + (usingNos ? 40 : 0);
        engineOsc.frequency.setTargetAtTime(baseFreq, audioCtx.currentTime, 0.04);
        engineOsc2.frequency.setTargetAtTime(baseFreq * 0.5, audioCtx.currentTime, 0.04);
        engineGain.gain.setTargetAtTime(0.06 + rpm * 0.07, audioCtx.currentTime, 0.05);
      }

      // Drift + punkty + kasa + pisk opon
      const slip = Math.abs(lat);
      const drifting = slip > 4.0 && kmh > 25;
      if (soundEnabled && screechGain) {
        screechGain.gain.setTargetAtTime(drifting ? Math.min(0.14, slip * 0.012) : 0, audioCtx.currentTime, 0.05);
      }

      if (drifting) {
        driftTimer = 1.3;
        currentDrift += slip * kmh * dt * 0.22;
        const rearX = carX - nfx * 1.45, rearZ = carZ - nfz * 1.45;
        addDriftFX(rearX + nrx * 0.85, rearZ + nrz * 0.85, angle);
        addDriftFX(rearX - nrx * 0.85, rearZ - nrz * 0.85, angle);
      } else if (driftTimer > 0) {
        driftTimer -= dt;
        if (driftTimer <= 0 && currentDrift > 0) {
          const mult = Math.min(5, 1 + Math.floor(currentDrift / 1800));
          const earned = Math.round((currentDrift * mult) * 0.35);
          save.cash += earned;
          persist();
          document.getElementById('hud-cash').innerText = '$' + save.cash.toLocaleString('pl-PL');
          currentDrift = 0;
        }
      }

      // Animacja dymu
      for (let i = smokes.length - 1; i >= 0; i--) {
        const s = smokes[i];
        s.life -= dt * 1.7;
        s.m.position.y += dt * 1.3;
        s.m.scale.addScalar(dt * 2.6);
        s.m.material.opacity = Math.max(0, s.life * 0.45);
        if (s.life <= 0) { scene.remove(s.m); smokes.splice(i, 1); }
      }

      // HUD
      document.getElementById('speed-val').innerText = kmh;
      document.getElementById('gear-val').innerText = gear;
      document.getElementById('rpm-fill').style.width = (rpm * 100) + '%';
      document.getElementById('nitro-fill').style.width = nitro + '%';

      const bnr = document.getElementById('drift-banner');
      if (currentDrift > 15) {
        const mult = Math.min(5, 1 + Math.floor(currentDrift / 1800));
        bnr.classList.add('active');
        document.getElementById('live-pts').innerText = '+' + Math.round(currentDrift).toLocaleString('pl-PL');
        document.getElementById('live-mult').innerText = 'DRIFT x' + mult;
      } else {
        bnr.classList.remove('active');
      }

      // Minimapa
      mmCtx.clearRect(0, 0, 96, 96);
      mmCtx.strokeStyle = 'rgba(255,255,255,0.25)'; mmCtx.lineWidth = 2;
      mmCtx.beginPath(); mmCtx.arc(48, 48, 38, 0, Math.PI*2); mmCtx.stroke();
      mmCtx.beginPath(); mmCtx.arc(48, 48, 9, 0, Math.PI*2); mmCtx.stroke();
      const mx = 48 + (carX / 145) * 40, mz = 48 + (carZ / 145) * 40;
      mmCtx.fillStyle = '#ff2a85';
      mmCtx.beginPath(); mmCtx.arc(mx, mz, 4, 0, Math.PI*2); mmCtx.fill();

      // Kamera
      if (camMode === 0) {
        camera.position.lerp(new THREE.Vector3(carX - nfx * 9.2, 3.8, carZ - nfz * 9.2), dt * 6.5);
        camera.lookAt(carX + nfx * 4.5, 1.0, carZ + nfz * 4.5);
      } else if (camMode === 1) {
        camera.position.set(carX + nfx * 0.45, 1.5, carZ + nfz * 0.45);
        camera.lookAt(carX + nfx * 22, 1.1, carZ + nfz * 22);
      } else {
        camera.position.lerp(new THREE.Vector3(carX, 24, carZ - 14), dt * 5);
        camera.lookAt(carX, 0, carZ);
      }

      renderer.render(scene, camera);
    }

    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });

    renderMenu();
    animate();
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
