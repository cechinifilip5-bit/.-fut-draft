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
  <title>HORIZON DRIFT 3D</title>
  <style>
    * { box-sizing: border-box; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; }
    html, body {
      margin: 0; padding: 0; width: 100%; height: 100%;
      overflow: hidden; background: #090b16;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      touch-action: none;
    }
    #canvas-container { position: fixed; inset: 0; }

    /* HUD Forza Style */
    .hud-top {
      position: fixed; top: env(safe-area-inset-top, 12px); left: 14px; right: 14px;
      display: flex; justify-content: space-between; align-items: flex-start;
      pointer-events: none; z-index: 10;
    }
    .score-box {
      background: rgba(10, 14, 28, 0.72);
      border-left: 4px solid #ff2a85;
      padding: 8px 14px; border-radius: 8px;
      backdrop-filter: blur(6px);
    }
    .score-label { font-size: 10px; color: #94a3b8; font-weight: 800; letter-spacing: 1px; }
    .score-val { font-size: 22px; font-weight: 900; color: #fff; font-variant-numeric: tabular-nums; }

    .drift-live {
      text-align: center;
      opacity: 0; transition: opacity 0.15s, transform 0.15s;
      transform: scale(0.9);
    }
    .drift-live.active { opacity: 1; transform: scale(1); }
    .drift-pts {
      font-size: 28px; font-weight: 900; color: #facc15;
      text-shadow: 0 0 14px rgba(250, 204, 21, 0.8);
    }
    .drift-mult {
      display: inline-block; background: #ff2a85; color: #fff;
      font-size: 13px; font-weight: 900; padding: 2px 8px; border-radius: 6px;
    }

    .cam-btn {
      pointer-events: auto;
      background: rgba(10, 14, 28, 0.75); color: #fff;
      border: 1px solid rgba(255,255,255,0.25);
      padding: 8px 12px; border-radius: 10px;
      font-size: 12px; font-weight: 800;
    }

    .speedo {
      position: fixed; bottom: 135px; right: 16px;
      background: rgba(10, 14, 28, 0.72);
      border-right: 4px solid #38bdf8;
      padding: 6px 12px; border-radius: 8px; text-align: right;
      pointer-events: none; z-index: 10;
    }
    .speed-num { font-size: 28px; font-weight: 900; color: #fff; line-height: 1; font-variant-numeric: tabular-nums; }
    .speed-unit { font-size: 10px; color: #38bdf8; font-weight: 800; }

    /* Sterowanie dotykowe iPhone */
    .controls {
      position: fixed; bottom: max(16px, env(safe-area-inset-bottom)); left: 14px; right: 14px;
      display: flex; justify-content: space-between; align-items: flex-end;
      pointer-events: none; z-index: 20;
    }
    .ctrl-group { display: flex; gap: 10px; pointer-events: auto; }
    .btn {
      width: 68px; height: 68px; border-radius: 18px;
      background: rgba(255, 255, 255, 0.14);
      border: 2px solid rgba(255, 255, 255, 0.3);
      color: #fff; font-size: 22px; font-weight: 900;
      display: flex; align-items: center; justify-content: center;
      backdrop-filter: blur(6px);
    }
    .btn.active { background: rgba(255, 255, 255, 0.38); transform: scale(0.94); }
    .btn-gas { height: 84px; background: rgba(34, 197, 94, 0.35); border-color: #4ade80; font-size: 13px; }
    .btn-brake { height: 64px; background: rgba(239, 68, 68, 0.35); border-color: #f87171; font-size: 12px; }
    .btn-drift {
      width: 74px; height: 64px;
      background: rgba(255, 42, 133, 0.38); border-color: #ff2a85;
      font-size: 11px; text-align: center;
    }
  </style>
</head>
<body>
  <div id="canvas-container"></div>

  <div class="hud-top">
    <div class="score-box">
      <div class="score-label">WYNIK DRIFTU</div>
      <div class="score-val" id="total-score">0</div>
    </div>
    <div class="drift-live" id="drift-live">
      <div class="drift-pts" id="live-pts">+0</div>
      <div class="drift-mult" id="live-mult">DRIFT x1</div>
    </div>
    <button class="cam-btn" onclick="toggleCamera()">📷 KAMERA</button>
  </div>

  <div class="speedo">
    <div class="speed-num" id="speed-val">0</div>
    <div class="speed-unit">KM/H • <span id="gear-val">1</span></div>
  </div>

  <div class="controls">
    <div class="ctrl-group">
      <div class="btn" id="btn-left">◀</div>
      <div class="btn" id="btn-right">▶</div>
    </div>
    <div class="ctrl-group" style="align-items: flex-end;">
      <div class="btn btn-drift" id="btn-handbrake">RĘCZNY<br>DRIFT</div>
      <div class="btn btn-brake" id="btn-brake">HAM</div>
      <div class="btn btn-gas" id="btn-gas">GAZ</div>
    </div>
  </div>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <script>
    // --- SCENA 3D ---
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0b0e20);
    scene.fog = new THREE.FogExp2(0x0b0e20, 0.0055);

    const camera = new THREE.PerspectiveCamera(65, window.innerWidth / window.innerHeight, 0.1, 400);
    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    document.getElementById('canvas-container').appendChild(renderer.domElement);

    // Światła (klimat nocnego festiwalu)
    scene.add(new THREE.AmbientLight(0x8899cc, 0.7));
    const dirLight = new THREE.DirectionalLight(0xffb4a2, 1.1);
    dirLight.position.set(40, 80, 30);
    scene.add(dirLight);

    // Asfalt + linie toru
    const groundGeo = new THREE.PlaneGeometry(500, 500);
    const groundMat = new THREE.MeshStandardMaterial({ color: 0x1a1d24, roughness: 0.85, metalness: 0.1 });
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.rotation.x = -Math.PI / 2;
    scene.add(ground);

    const grid = new THREE.GridHelper(500, 80, 0xff2a85, 0x262b38);
    grid.position.y = 0.02;
    scene.add(grid);

    // Owalny tor driftowy (pachołki / barierki neonowe)
    function createTrackMarkers() {
      const matPink = new THREE.MeshBasicMaterial({ color: 0xff2a85 });
      const matCyan = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });
      const pillarGeo = new THREE.BoxGeometry(1.2, 3.5, 1.2);

      // Zewnętrzny i wewnętrzny okrąg do driftowania
      for (let i = 0; i < 36; i++) {
        const a = (i / 36) * Math.PI * 2;
        const pOut = new THREE.Mesh(pillarGeo, i % 2 ? matPink : matCyan);
        pOut.position.set(Math.cos(a) * 85, 1.75, Math.sin(a) * 60);
        scene.add(pOut);

        if (i % 2 === 0) {
          const pIn = new THREE.Mesh(pillarGeo, matCyan);
          pIn.position.set(Math.cos(a) * 35, 1.75, Math.sin(a) * 22);
          scene.add(pIn);
        }
      }
    }
    createTrackMarkers();

    // --- MODEL AUTA 3D ---
    const carGroup = new THREE.Group();
    scene.add(carGroup);

    // Karoseria
    const bodyMat = new THREE.MeshStandardMaterial({ color: 0xff1e56, metalness: 0.6, roughness: 0.25 });
    const body = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.65, 4.4), bodyMat);
    body.position.y = 0.65;
    carGroup.add(body);

    // Kabina / szyby
    const cabinMat = new THREE.MeshStandardMaterial({ color: 0x111827, metalness: 0.9, roughness: 0.1 });
    const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.65, 0.55, 2.1), cabinMat);
    cabin.position.set(0, 1.18, -0.2);
    carGroup.add(cabin);

    // Spojler
    const spoilerMat = new THREE.MeshStandardMaterial({ color: 0x111111 });
    const wing = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.1, 0.45), spoilerMat);
    wing.position.set(0, 1.25, -2.0);
    carGroup.add(wing);

    // Światła przednie i tylne
    const headMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
    const tailMat = new THREE.MeshBasicMaterial({ color: 0xff0033 });
    [-0.65, 0.65].forEach(x => {
      const hl = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.18, 0.1), headMat);
      hl.position.set(x, 0.72, 2.2);
      carGroup.add(hl);
      const tl = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.18, 0.1), tailMat);
      tl.position.set(x, 0.75, -2.2);
      carGroup.add(tl);
    });

    // Koła
    const wheelGeo = new THREE.CylinderGeometry(0.42, 0.42, 0.32, 16);
    wheelGeo.rotateZ(Math.PI / 2);
    const wheelMat = new THREE.MeshStandardMaterial({ color: 0x18181b, roughness: 0.9 });
    const wheels = [];
    const wheelPositions = [
      [-1.02, 0.42, 1.35], [1.02, 0.42, 1.35],
      [-1.02, 0.42, -1.35], [1.02, 0.42, -1.35]
    ];
    wheelPositions.forEach(pos => {
      const w = new THREE.Mesh(wheelGeo, wheelMat);
      w.position.set(...pos);
      carGroup.add(w);
      wheels.push(w);
    });

    // Neon pod autem
    const underglow = new THREE.PointLight(0xff2a85, 2.2, 8);
    underglow.position.set(0, 0.3, 0);
    carGroup.add(underglow);

    // --- DYM SPOD OPON ---
    const smokeParticles = [];
    const smokeGeo = new THREE.SphereGeometry(0.35, 6, 6);
    const smokeMatBase = new THREE.MeshBasicMaterial({ color: 0xd1d5db, transparent: true, opacity: 0.55 });

    function spawnSmoke(x, z) {
      const m = new THREE.Mesh(smokeGeo, smokeMatBase.clone());
      m.position.set(x + (Math.random() - 0.5) * 0.4, 0.3, z + (Math.random() - 0.5) * 0.4);
      scene.add(m);
      smokeParticles.push({ mesh: m, life: 1.0 });
    }

    // --- STEROWANIE (DOTYK + KLAWIATURA) ---
    const input = { left: false, right: false, gas: false, brake: false, handbrake: false };

    function bindTouch(id, key) {
      const el = document.getElementById(id);
      const on = (e) => { e.preventDefault(); input[key] = true; el.classList.add('active'); };
      const off = (e) => { e.preventDefault(); input[key] = false; el.classList.remove('active'); };
      el.addEventListener('touchstart', on, { passive: false });
      el.addEventListener('touchend', off, { passive: false });
      el.addEventListener('touchcancel', off, { passive: false });
      el.addEventListener('mousedown', on);
      el.addEventListener('mouseup', off);
      el.addEventListener('mouseleave', off);
    }
    bindTouch('btn-left', 'left');
    bindTouch('btn-right', 'right');
    bindTouch('btn-gas', 'gas');
    bindTouch('btn-brake', 'brake');
    bindTouch('btn-handbrake', 'handbrake');

    window.addEventListener('keydown', e => {
      if (e.key === 'ArrowLeft' || e.key === 'a') input.left = true;
      if (e.key === 'ArrowRight' || e.key === 'd') input.right = true;
      if (e.key === 'ArrowUp' || e.key === 'w') input.gas = true;
      if (e.key === 'ArrowDown' || e.key === 's') input.brake = true;
      if (e.key === ' ') input.handbrake = true;
    });
    window.addEventListener('keyup', e => {
      if (e.key === 'ArrowLeft' || e.key === 'a') input.left = false;
      if (e.key === 'ArrowRight' || e.key === 'd') input.right = false;
      if (e.key === 'ArrowUp' || e.key === 'w') input.gas = false;
      if (e.key === 'ArrowDown' || e.key === 's') input.brake = false;
      if (e.key === ' ') input.handbrake = false;
    });

    // --- FIZYKA DRIFTU ---
    let carX = 0, carZ = 42, angle = Math.PI / 2;
    let vx = 0, vz = 0, angularVel = 0;
    let totalScore = 0, currentDrift = 0, driftTimer = 0;
    let camMode = 0;

    function toggleCamera() { camMode = (camMode + 1) % 3; }

    const clock = new THREE.Clock();

    function animate() {
      requestAnimationFrame(animate);
      const dt = Math.min(clock.getDelta(), 0.05);

      const forwardX = Math.sin(angle);
      const forwardZ = Math.cos(angle);
      const rightX = Math.cos(angle);
      const rightZ = -Math.sin(angle);

      // Rozkład prędkości na przód i bok (poślizg)
      let forwardSpeed = vx * forwardX + vz * forwardZ;
      let lateralSpeed = vx * rightX + vz * rightZ;

      // Przyspieszenie i hamowanie
      const accel = 34;
      if (input.gas) forwardSpeed += accel * dt;
      if (input.brake) forwardSpeed -= 38 * dt;

      // Opór powietrza
      forwardSpeed *= (1 - 0.45 * dt);
      forwardSpeed = Math.max(-18, Math.min(58, forwardSpeed));

      // Skręcanie
      let steer = 0;
      if (input.left) steer += 1;
      if (input.right) steer -= 1;

      const speedFactor = Math.min(1, Math.abs(forwardSpeed) / 8);
      const turnPower = input.handbrake ? 3.4 : 2.3;
      const targetAngVel = steer * turnPower * speedFactor * (forwardSpeed >= -0.5 ? 1 : -1);
      angularVel += (targetAngVel - angularVel) * Math.min(1, dt * 8);
      angle += angularVel * dt;

      // Przyczepność boczna (niska na ręcznym = soczysty drift!)
      const grip = input.handbrake ? 1.15 : 3.2;
      lateralSpeed *= Math.max(0, 1 - grip * dt);

      // Składanie wektora prędkości z powrotem
      const newFx = Math.sin(angle), newFz = Math.cos(angle);
      const newRx = Math.cos(angle), newRz = -Math.sin(angle);
      vx = newFx * forwardSpeed + newRx * lateralSpeed;
      vz = newFz * forwardSpeed + newRz * lateralSpeed;

      carX += vx * dt;
      carZ += vz * dt;

      // Granice areny
      carX = Math.max(-220, Math.min(220, carX));
      carZ = Math.max(-220, Math.min(220, carZ));

      // Aktualizacja modelu auta
      carGroup.position.set(carX, 0, carZ);
      carGroup.rotation.y = angle;
      // Przechył karoserii w zakręcie
      body.rotation.z = THREE.MathUtils.lerp(body.rotation.z, lateralSpeed * 0.012, dt * 8);
      wheels[0].rotation.y = steer * 0.45;
      wheels[1].rotation.y = steer * 0.45;

      // System punktów za drift + dym
      const speedKmh = Math.round(Math.hypot(vx, vz) * 4.2);
      const isDrifting = Math.abs(lateralSpeed) > 4.2 && speedKmh > 25;

      if (isDrifting) {
        driftTimer = 1.2;
        currentDrift += Math.abs(lateralSpeed) * speedKmh * dt * 0.18;
        if (Math.random() < 0.75) {
          const rearX = carX - newFx * 1.4;
          const rearZ = carZ - newFz * 1.4;
          spawnSmoke(rearX + newRx * 0.9, rearZ + newRz * 0.9);
          spawnSmoke(rearX - newRx * 0.9, rearZ - newRz * 0.9);
        }
      } else if (driftTimer > 0) {
        driftTimer -= dt;
        if (driftTimer <= 0 && currentDrift > 0) {
          const mult = Math.min(5, 1 + Math.floor(currentDrift / 1500));
          totalScore += Math.round(currentDrift * mult);
          currentDrift = 0;
          document.getElementById('total-score').innerText = totalScore.toLocaleString('pl-PL');
        }
      }

      // HUD
      document.getElementById('speed-val').innerText = speedKmh;
      document.getElementById('gear-val').innerText = Math.min(6, Math.max(1, Math.ceil(speedKmh / 40)));
      const liveEl = document.getElementById('drift-live');
      if (currentDrift > 10) {
        const mult = Math.min(5, 1 + Math.floor(currentDrift / 1500));
        liveEl.classList.add('active');
        document.getElementById('live-pts').innerText = '+' + Math.round(currentDrift).toLocaleString('pl-PL');
        document.getElementById('live-mult').innerText = 'DRIFT x' + mult;
      } else {
        liveEl.classList.remove('active');
      }

      // Animacja dymu
      for (let i = smokeParticles.length - 1; i >= 0; i--) {
        const p = smokeParticles[i];
        p.life -= dt * 1.8;
        p.mesh.position.y += dt * 1.2;
        p.mesh.scale.addScalar(dt * 2.5);
        p.mesh.material.opacity = Math.max(0, p.life * 0.5);
        if (p.life <= 0) {
          scene.remove(p.mesh);
          smokeParticles.splice(i, 1);
        }
      }

      // Kamera
      if (camMode === 0) {
        // Dynamiczna kamera zza auta
        const camX = carX - newFx * 9.5;
        const camZ = carZ - newFz * 9.5;
        camera.position.lerp(new THREE.Vector3(camX, 4.2, camZ), dt * 6);
        camera.lookAt(carX + newFx * 4, 1.0, carZ + newFz * 4);
      } else if (camMode === 1) {
        // Kamera z maski
        camera.position.set(carX + newFx * 0.4, 1.55, carZ + newFz * 0.4);
        camera.lookAt(carX + newFx * 20, 1.2, carZ + newFz * 20);
      } else {
        // Kamera z góry (arkadowa)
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
