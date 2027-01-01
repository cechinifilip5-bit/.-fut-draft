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
  <title>HORIZON DRIFT ULTRA 3D</title>
  <style>
    * { box-sizing: border-box; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; }
    html, body {
      margin: 0; padding: 0; width: 100%; height: 100%;
      overflow: hidden; background: #070810; color: #fff;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      touch-action: none;
    }
    #canvas-container { position: fixed; inset: 0; }

    /* SHOWROOM / MENU (przezroczyste, żeby było widać auto 3D!) */
    .menu-ui {
      position: fixed; inset: 0; z-index: 40;
      pointer-events: none;
      display: flex; flex-direction: column; justify-content: space-between;
      padding: max(12px, env(safe-area-inset-top)) 14px max(12px, env(safe-area-inset-bottom));
    }
    .menu-ui.hidden { display: none; }

    .menu-top {
      display: flex; justify-content: space-between; align-items: center;
      pointer-events: auto;
    }
    .brand {
      background: rgba(10, 12, 22, 0.72); backdrop-filter: blur(10px);
      padding: 8px 14px; border-radius: 14px; border: 1px solid rgba(255,255,255,0.14);
    }
    .brand-title { font-size: 18px; font-weight: 900; font-style: italic; letter-spacing: 0.8px; }
    .brand-title span { color: #ff2a85; }
    .brand-sub { font-size: 10px; color: #94a3b8; font-weight: 700; }

    .cash-box {
      background: rgba(10, 12, 22, 0.78); backdrop-filter: blur(10px);
      border: 1px solid rgba(74, 222, 128, 0.5); color: #4ade80;
      padding: 8px 14px; border-radius: 14px; font-weight: 900; font-size: 15px;
    }

    .drag-hint {
      align-self: center;
      background: rgba(0,0,0,0.45); padding: 4px 12px; border-radius: 20px;
      font-size: 11px; color: rgba(255,255,255,0.75); font-weight: 700;
    }

    .menu-bottom {
      pointer-events: auto;
      background: rgba(10, 12, 24, 0.82); backdrop-filter: blur(14px);
      border: 1px solid rgba(255,255,255,0.14); border-radius: 20px;
      padding: 12px; max-height: 52vh; display: flex; flex-direction: column; gap: 10px;
    }
    .tabs { display: flex; gap: 6px; }
    .tab-btn {
      flex: 1; padding: 9px 6px; border-radius: 10px; border: none;
      background: rgba(255,255,255,0.08); color: #cbd5e1;
      font-weight: 800; font-size: 12px; cursor: pointer;
    }
    .tab-btn.active { background: #ff2a85; color: #fff; }

    .tab-content { display: none; overflow-x: auto; gap: 8px; padding-bottom: 4px; }
    .tab-content.active { display: flex; }

    .card {
      min-width: 158px; flex: 0 0 auto;
      background: rgba(255,255,255,0.06); border: 1.5px solid rgba(255,255,255,0.12);
      border-radius: 14px; padding: 10px; display: flex; flex-direction: column; justify-content: space-between;
    }
    .card.selected { border-color: #38bdf8; background: rgba(56,189,248,0.16); }
    .c-name { font-size: 13px; font-weight: 900; }
    .c-meta { font-size: 10px; color: #94a3b8; margin: 3px 0 6px; }
    .bar { height: 4px; background: rgba(255,255,255,0.12); border-radius: 3px; overflow: hidden; margin-bottom: 6px; }
    .bar-fill { height: 100%; background: linear-gradient(90deg, #38bdf8, #ff2a85); }

    .btn-sm {
      width: 100%; padding: 7px; border: none; border-radius: 8px;
      font-weight: 900; font-size: 11px; cursor: pointer;
      background: #38bdf8; color: #05101c;
    }
    .btn-sm.buy { background: #22c55e; color: #042410; }
    .btn-sm.eq { background: rgba(255,255,255,0.15); color: #fff; }
    .btn-sm:disabled { opacity: 0.35; }

    .custom-row { display: flex; flex-direction: column; gap: 8px; width: 100%; }
    .swatches { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
    .sw-lbl { font-size: 11px; color: #94a3b8; font-weight: 800; min-width: 58px; }
    .sw {
      width: 26px; height: 26px; border-radius: 50%;
      border: 2px solid rgba(255,255,255,0.45); cursor: pointer;
    }
    .sw.active { transform: scale(1.18); border-color: #fff; box-shadow: 0 0 8px #fff; }

    .play-btn {
      width: 100%; padding: 13px; border: none; border-radius: 14px;
      background: linear-gradient(90deg, #ff2a85, #ff6b35);
      color: #fff; font-size: 15px; font-weight: 900; letter-spacing: 0.8px;
      box-shadow: 0 4px 20px rgba(255,42,133,0.45); cursor: pointer;
    }

    /* HUD W GRZE */
    .hud { position: fixed; inset: 0; z-index: 30; pointer-events: none; }
    .hud.hidden { display: none; }
    .hud-top {
      position: absolute; top: max(10px, env(safe-area-inset-top)); left: 12px; right: 12px;
      display: flex; justify-content: space-between; align-items: flex-start;
    }
    .hud-pill {
      background: rgba(8, 10, 20, 0.72); backdrop-filter: blur(8px);
      border-left: 3px solid #ff2a85; padding: 6px 12px; border-radius: 10px;
    }
    .h-lbl { font-size: 9px; color: #94a3b8; font-weight: 800; }
    .h-val { font-size: 17px; font-weight: 900; font-variant-numeric: tabular-nums; }

    .drift-pop {
      text-align: center; opacity: 0; transform: scale(0.9); transition: all 0.14s;
    }
    .drift-pop.active { opacity: 1; transform: scale(1); }
    .d-pts { font-size: 26px; font-weight: 900; color: #facc15; text-shadow: 0 0 14px rgba(250,204,21,0.8); }
    .d-tag { display: inline-block; background: #ff2a85; padding: 2px 8px; border-radius: 6px; font-size: 11px; font-weight: 900; }

    .hud-btns { display: flex; gap: 6px; pointer-events: auto; }
    .icon-btn {
      background: rgba(8, 10, 20, 0.78); color: #fff; backdrop-filter: blur(8px);
      border: 1px solid rgba(255,255,255,0.2); border-radius: 10px;
      padding: 8px 10px; font-size: 12px; font-weight: 800;
    }

    #minimap {
      position: absolute; top: 66px; left: 12px;
      width: 90px; height: 90px; border-radius: 50%;
      background: rgba(8, 10, 20, 0.72); border: 2px solid rgba(255,255,255,0.22);
    }

    .dash {
      position: absolute; bottom: 112px; right: 12px;
      background: rgba(8, 10, 20, 0.76); backdrop-filter: blur(8px);
      border-right: 3px solid #38bdf8; padding: 7px 12px; border-radius: 12px;
      text-align: right; min-width: 112px;
    }
    .spd { font-size: 28px; font-weight: 900; line-height: 1; font-variant-numeric: tabular-nums; }
    .gear { font-size: 10px; color: #38bdf8; font-weight: 800; margin-top: 2px; }
    .rpm-b { height: 5px; background: rgba(255,255,255,0.14); border-radius: 3px; margin-top: 5px; overflow: hidden; }
    .rpm-f { height: 100%; width: 0%; background: linear-gradient(90deg, #22c55e, #facc15, #ef4444); }
    .nos-b { height: 4px; background: rgba(255,255,255,0.14); border-radius: 3px; margin-top: 4px; overflow: hidden; }
    .nos-f { height: 100%; width: 100%; background: #38bdf8; }

    .controls {
      position: absolute; bottom: max(10px, env(safe-area-inset-bottom)); left: 12px; right: 12px;
      display: flex; justify-content: space-between; align-items: flex-end;
    }
    .c-grp { display: flex; gap: 8px; pointer-events: auto; align-items: flex-end; }
    .tbtn {
      width: 64px; height: 64px; border-radius: 18px;
      background: rgba(255,255,255,0.12); border: 2px solid rgba(255,255,255,0.28);
      color: #fff; font-size: 22px; font-weight: 900;
      display: flex; align-items: center; justify-content: center;
      backdrop-filter: blur(6px);
    }
    .tbtn.active { background: rgba(255,255,255,0.36); transform: scale(0.93); }
    .t-gas { height: 80px; background: rgba(34,197,94,0.3); border-color: #4ade80; font-size: 13px; }
    .t-brk { height: 58px; width: 56px; background: rgba(239,68,68,0.3); border-color: #f87171; font-size: 11px; }
    .t-hb  { width: 66px; height: 58px; background: rgba(255,42,133,0.34); border-color: #ff2a85; font-size: 11px; }
    .t-nos { width: 56px; height: 58px; background: rgba(56,189,248,0.34); border-color: #38bdf8; font-size: 12px; }
  </style>
</head>
<body>
  <div id="canvas-container"></div>

  <!-- SHOWROOM MENU -->
  <div class="menu-ui" id="menu-ui">
    <div class="menu-top">
      <div class="brand">
        <div class="brand-title">HORIZON <span>DRIFT ULTRA</span></div>
        <div class="brand-sub" id="car-badge">Silvia S15 • 340 KM</div>
      </div>
      <div class="cash-box" id="menu-cash">$2 000</div>
    </div>

    <div class="drag-hint">👆 Przeciągnij palcem, aby obrócić auto 3D</div>

    <div class="menu-bottom">
      <div class="tabs">
        <button class="tab-btn active" onclick="switchTab('cars', this)">🏎️ AUTA</button>
        <button class="tab-btn" onclick="switchTab('tuning', this)">🔧 TUNING</button>
        <button class="tab-btn" onclick="switchTab('visual', this)">🎨 WYGLĄD</button>
      </div>

      <div class="tab-content active" id="tab-cars"></div>
      <div class="tab-content" id="tab-tuning"></div>
      <div class="tab-content" id="tab-visual">
        <div class="custom-row">
          <div class="swatches" id="sw-paint"><span class="sw-lbl">Lakier</span></div>
          <div class="swatches" id="sw-rim"><span class="sw-lbl">Felgi</span></div>
          <div class="swatches" id="sw-neon"><span class="sw-lbl">Neon</span></div>
        </div>
      </div>

      <button class="play-btn" onclick="startGame()">▶ WYJEDŹ NA TOR</button>
    </div>
  </div>

  <!-- HUD W GRZE -->
  <div class="hud hidden" id="game-hud">
    <div class="hud-top">
      <div class="hud-pill">
        <div class="h-lbl">KONTO</div>
        <div class="h-val" id="hud-cash">$0</div>
      </div>
      <div class="drift-pop" id="drift-pop">
        <div class="d-pts" id="live-pts">+0</div>
        <div class="d-tag" id="live-mult">DRIFT x1</div>
      </div>
      <div class="hud-btns">
        <button class="icon-btn" onclick="toggleCamera()">📷</button>
        <button class="icon-btn" onclick="toggleSound()" id="snd-btn">🔊</button>
        <button class="icon-btn" onclick="openMenu()">⚙ GARAŻ</button>
      </div>
    </div>

    <canvas id="minimap" width="90" height="90"></canvas>

    <div class="dash">
      <div class="spd" id="speed-val">0</div>
      <div class="gear">KM/H • BIEG <span id="gear-val">1</span></div>
      <div class="rpm-b"><div class="rpm-f" id="rpm-fill"></div></div>
      <div class="nos-b"><div class="nos-f" id="nitro-fill"></div></div>
    </div>

    <div class="controls">
      <div class="c-grp">
        <div class="tbtn" id="btn-left">◀</div>
        <div class="tbtn" id="btn-right">▶</div>
      </div>
      <div class="c-grp">
        <div class="tbtn t-nos" id="btn-nitro">NOS</div>
        <div class="tbtn t-hb" id="btn-hb">RĘCZNY</div>
        <div class="tbtn t-brk" id="btn-brk">HAM</div>
        <div class="tbtn t-gas" id="btn-gas">GAZ</div>
      </div>
    </div>
  </div>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <script>
    // --- BAZA AUT I ZAPIS ---
    const CARS = [
      { id: 's15', name: 'Silvia S15 Spec-R', hp: 340, price: 0, power: 37, maxSpd: 58, drift: 1.05, wid: 1.88, col: '#e11d48' },
      { id: 'm3', name: 'BMW M4 Competition', hp: 510, price: 6500, power: 43, maxSpd: 65, drift: 1.14, wid: 1.94, col: '#2563eb' },
      { id: 'supra', name: 'Supra MK4 2JZ-GTE', hp: 680, price: 16000, power: 49, maxSpd: 72, drift: 1.22, wid: 1.98, col: '#f97316' },
      { id: 'gtr', name: 'GT-R R35 Nismo', hp: 850, price: 32000, power: 56, maxSpd: 79, drift: 1.30, wid: 2.02, col: '#f1f5f9' }
    ];
    const PAINTS = ['#e11d48', '#2563eb', '#f97316', '#10b981', '#eab308', '#9333ea', '#f1f5f9', '#18181b'];
    const RIMS   = ['#e2e8f0', '#18181b', '#facc15', '#ef4444', '#38bdf8'];
    const NEONS  = ['#ff2a85', '#38bdf8', '#22c55e', '#facc15', '#a855f7', '#000000'];

    let save = JSON.parse(localStorage.getItem('horizon_ultra_v2') || 'null') || {
      cash: 2000, owned: ['s15'], selected: 's15',
      paint: '#e11d48', rim: '#e2e8f0', neon: '#ff2a85',
      upgrades: { engine: 1, turbo: 1, drift: 1, nitro: 1 }
    };
    function persist() { localStorage.setItem('horizon_ultra_v2', JSON.stringify(save)); }

    // --- SILNIK DŹWIĘKOWY (SILNIK + TURBO BLOW-OFF + PISK OPON) ---
    let audioCtx = null, osc1, osc2, oscSub, engGain, screechGain, soundOn = true;
    let wasGas = false;

    function initAudio() {
      if (audioCtx) { if (audioCtx.state === 'suspended') audioCtx.resume(); return; }
      const AC = window.AudioContext || window.webkitAudioContext;
      audioCtx = new AC();

      osc1 = audioCtx.createOscillator(); osc1.type = 'sawtooth';
      osc2 = audioCtx.createOscillator(); osc2.type = 'triangle';
      oscSub = audioCtx.createOscillator(); oscSub.type = 'sine';

      const filt = audioCtx.createBiquadFilter();
      filt.type = 'lowpass'; filt.frequency.value = 460;
      engGain = audioCtx.createGain(); engGain.gain.value = 0;

      osc1.connect(filt); osc2.connect(filt); oscSub.connect(filt);
      filt.connect(engGain); engGain.connect(audioCtx.destination);
      osc1.start(); osc2.start(); oscSub.start();

      // Pisk opon
      const buf = audioCtx.createBuffer(1, audioCtx.sampleRate * 2, audioCtx.sampleRate);
      const ch = buf.getChannelData(0);
      for (let i = 0; i < ch.length; i++) ch[i] = Math.random() * 2 - 1;
      const src = audioCtx.createBufferSource(); src.buffer = buf; src.loop = true;
      const bp = audioCtx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 1420; bp.Q.value = 7;
      screechGain = audioCtx.createGain(); screechGain.gain.value = 0;
      src.connect(bp); bp.connect(screechGain); screechGain.connect(audioCtx.destination);
      src.start();
    }

    // Świst turbo (blow-off) przy odpuszczeniu gazu
    function playTurboFlutter() {
      if (!soundOn || !audioCtx) return;
      const now = audioCtx.currentTime;
      const o = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      o.type = 'sine';
      o.frequency.setValueAtTime(1900, now);
      o.frequency.exponentialRampToValueAtTime(600, now + 0.22);
      g.gain.setValueAtTime(0.05, now);
      g.gain.exponentialRampToValueAtTime(0.001, now + 0.22);
      o.connect(g); g.connect(audioCtx.destination);
      o.start(now); o.stop(now + 0.24);
    }

    function toggleSound() {
      soundOn = !soundOn;
      document.getElementById('snd-btn').innerText = soundOn ? '🔊' : '🔇';
      if (!soundOn && engGain) { engGain.gain.value = 0; screechGain.gain.value = 0; }
    }

    // --- SCENA 3D + ODBICIA LAKIERU (PMREM) ---
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(58, window.innerWidth / window.innerHeight, 0.1, 700);
    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;
    document.getElementById('canvas-container').appendChild(renderer.domElement);

    // Proceduralne niebo (zachód słońca Forza Horizon) + mapa odbić dla lakieru!
    function createSkyAndEnv() {
      const c = document.createElement('canvas');
      c.width = 512; c.height = 256;
      const ctx = c.getContext('2d');
      const grad = ctx.createLinearGradient(0, 0, 0, 256);
      grad.addColorStop(0.0, '#0f172a');
      grad.addColorStop(0.38, '#3b1d5e');
      grad.addColorStop(0.55, '#db2777');
      grad.addColorStop(0.68, '#fb923c');
      grad.addColorStop(0.76, '#fef08a');
      grad.addColorStop(1.0, '#1e293b');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, 512, 256);

      // Słońce na horyzoncie
      ctx.fillStyle = '#fffbeb';
      ctx.beginPath(); ctx.arc(256, 175, 22, 0, Math.PI * 2); ctx.fill();

      const tex = new THREE.CanvasTexture(c);
      tex.mapping = THREE.EquirectangularReflectionMapping;
      scene.background = tex;

      const pmrem = new THREE.PMREMGenerator(renderer);
      scene.environment = pmrem.fromEquirectangular(tex).texture;
      pmrem.dispose();
    }
    createSkyAndEnv();
    scene.fog = new THREE.FogExp2(0x281838, 0.0024);

    // Światła
    scene.add(new THREE.HemisphereLight(0xffb4a2, 0x1e293b, 0.65));
    const sun = new THREE.DirectionalLight(0xffb380, 1.6);
    sun.position.set(100, 120, -140);
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    sun.shadow.camera.left = -130; sun.shadow.camera.right = 130;
    sun.shadow.camera.top = 130; sun.shadow.camera.bottom = -130;
    scene.add(sun);

    // --- ASFALT I MAPA ---
    function makeAsphalt() {
      const c = document.createElement('canvas'); c.width = 256; c.height = 256;
      const ctx = c.getContext('2d');
      ctx.fillStyle = '#242730'; ctx.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 6000; i++) {
        const v = 28 + Math.floor(Math.random() * 24);
        ctx.fillStyle = `rgb(${v},${v},${v+5})`;
        ctx.fillRect(Math.random()*256, Math.random()*256, 2, 2);
      }
      const t = new THREE.CanvasTexture(c);
      t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(95, 95);
      return t;
    }
    const ground = new THREE.Mesh(
      new THREE.PlaneGeometry(900, 900),
      new THREE.MeshStandardMaterial({ map: makeAsphalt(), roughness: 0.78, metalness: 0.15 })
    );
    ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true;
    scene.add(ground);

    function buildWorld() {
      // Czerwono-białe tarki (krawężniki) na rondzie i zewnętrznym torze
      const curbTex = (() => {
        const c = document.createElement('canvas'); c.width = 64; c.height = 64;
        const ctx = c.getContext('2d');
        ctx.fillStyle = '#ef4444'; ctx.fillRect(0, 0, 32, 64);
        ctx.fillStyle = '#f8fafc'; ctx.fillRect(32, 0, 32, 64);
        const t = new THREE.CanvasTexture(c);
        t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(40, 1);
        return t;
      })();
      const curbMat = new THREE.MeshStandardMaterial({ map: curbTex, roughness: 0.7 });

      const innerCurb = new THREE.Mesh(new THREE.RingGeometry(21, 23.5, 64), curbMat);
      innerCurb.rotation.x = -Math.PI / 2; innerCurb.position.y = 0.03; scene.add(innerCurb);

      const outerCurb = new THREE.Mesh(new THREE.RingGeometry(118, 121.5, 96), curbMat);
      outerCurb.rotation.x = -Math.PI / 2; outerCurb.position.y = 0.03; scene.add(outerCurb);

      // Gładki trawnik w środku ronda
      const island = new THREE.Mesh(
        new THREE.CylinderGeometry(21, 21.5, 0.5, 48),
        new THREE.MeshStandardMaterial({ color: 0x166534, roughness: 0.9 })
      );
      island.position.y = 0.25; island.receiveShadow = true; scene.add(island);

      // Góry na horyzoncie (gładkie stożki)
      const mtMat = new THREE.MeshStandardMaterial({ color: 0x1e1b38, roughness: 0.95 });
      for (let i = 0; i < 18; i++) {
        const a = (i / 18) * Math.PI * 2;
        const mt = new THREE.Mesh(new THREE.ConeGeometry(55 + (i%3)*25, 65 + (i%4)*25, 16), mtMat);
        mt.position.set(Math.cos(a) * 280, 28, Math.sin(a) * 280);
        scene.add(mt);
      }

      // Latarnie i gładkie drzewa wokół toru
      const poleMat = new THREE.MeshStandardMaterial({ color: 0x475569, metalness: 0.7, roughness: 0.3 });
      const bulbMat = new THREE.MeshBasicMaterial({ color: 0xfef08a });
      const leafMat = new THREE.MeshStandardMaterial({ color: 0x15803d, roughness: 0.85 });
      const trunkMat = new THREE.MeshStandardMaterial({ color: 0x451a03, roughness: 0.9 });

      for (let i = 0; i < 36; i++) {
        const a = (i / 36) * Math.PI * 2;
        if (i % 2 === 0) {
          const lx = Math.cos(a) * 124, lz = Math.sin(a) * 124;
          const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.22, 11, 10), poleMat);
          pole.position.set(lx, 5.5, lz);
          const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.5, 12, 12), bulbMat);
          bulb.position.set(lx, 11, lz);
          scene.add(pole, bulb);
        }
        const tx = Math.cos(a + 0.08) * 136, tz = Math.sin(a + 0.08) * 136;
        const tr = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.5, 3.5, 8), trunkMat);
        tr.position.set(tx, 1.75, tz);
        const cr = new THREE.Mesh(new THREE.SphereGeometry(3.2, 12, 10), leafMat);
        cr.position.set(tx, 5.5, tz); cr.castShadow = true;
        scene.add(tr, cr);
      }
    }
    buildWorld();

    // --- GŁADKI, OPŁYWOWY MODEL AUTA 3D (BEZ KLOCKÓW!) ---
    const carGroup = new THREE.Group();
    scene.add(carGroup);
    let bodyGroup, tailMat, flameL, flameR, underglow, wheels = [];

    function buildSmoothCar() {
      while (carGroup.children.length) carGroup.remove(carGroup.children[0]);
      wheels = [];
      const spec = CARS.find(c => c.id === save.selected) || CARS[0];
      const w = spec.wid;

      // Lakier z odbiciami (clearcoat)
      const paintMat = new THREE.MeshPhysicalMaterial({
        color: save.paint, metalness: 0.72, roughness: 0.16,
        clearcoat: 1.0, clearcoatRoughness: 0.06
      });
      const glassMat = new THREE.MeshPhysicalMaterial({
        color: 0x090d16, metalness: 0.9, roughness: 0.05, clearcoat: 1.0
      });
      const carbonMat = new THREE.MeshStandardMaterial({ color: 0x111827, metalness: 0.6, roughness: 0.35 });

      bodyGroup = new THREE.Group();

      // 1. Opływowy profil boczny nadwozia (ExtrudeGeometry z zaokrągleniem!)
      const shape = new THREE.Shape();
      shape.moveTo(-2.15, 0.32);     // tył dół
      shape.lineTo(2.15, 0.30);      // przód dół
      shape.quadraticCurveTo(2.30, 0.45, 2.22, 0.66); // przedni zderzak
      shape.quadraticCurveTo(1.70, 0.84, 1.05, 0.88); // opływowa maska
      shape.quadraticCurveTo(0.55, 1.28, 0.15, 1.32); // przednia szyba
      shape.lineTo(-0.75, 1.30);     // dach
      shape.quadraticCurveTo(-1.45, 1.20, -1.95, 0.92); // szyba fastback
      shape.lineTo(-2.20, 0.85);     // tylna klapa
      shape.quadraticCurveTo(-2.26, 0.55, -2.15, 0.32); // tylny zderzak

      const extrudeGeo = new THREE.ExtrudeGeometry(shape, {
        depth: w - 0.24, bevelEnabled: true,
        bevelThickness: 0.14, bevelSize: 0.12, bevelSegments: 5, curveSegments: 16
      });
      extrudeGeo.center();
      // Obrót tak, aby przód auta (+X w kształcie) patrzył w +Z
      extrudeGeo.rotateY(-Math.PI / 2);
      const mainBody = new THREE.Mesh(extrudeGeo, paintMat);
      mainBody.position.y = 0.78;
      mainBody.castShadow = true; mainBody.receiveShadow = true;
      bodyGroup.add(mainBody);

      // 2. Gładka kabina / szyby (lekko węższa, wystająca)
      const cabShape = new THREE.Shape();
      cabShape.moveTo(0.95, 0.86);
      cabShape.quadraticCurveTo(0.50, 1.27, 0.12, 1.31);
      cabShape.lineTo(-0.72, 1.29);
      cabShape.quadraticCurveTo(-1.35, 1.18, -1.78, 0.90);
      cabShape.closePath();

      const cabGeo = new THREE.ExtrudeGeometry(cabShape, {
        depth: w - 0.44, bevelEnabled: true,
        bevelThickness: 0.08, bevelSize: 0.06, bevelSegments: 4, curveSegments: 14
      });
      cabGeo.center();
      cabGeo.rotateY(-Math.PI / 2);
      const cabin = new THREE.Mesh(cabGeo, glassMat);
      cabin.position.set(0, 1.07, -0.36);
      bodyGroup.add(cabin);

      // 3. Przedni splitter, tylny dyfuzor i spojler GT
      const splitter = new THREE.Mesh(new THREE.BoxGeometry(w + 0.0
