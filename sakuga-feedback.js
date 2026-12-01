(() => {
  'use strict';

  const fx = window.SakugaFX;
  if (!fx || !fx.P || typeof fx.Spring !== 'function') return;

  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const lastByButton = new WeakMap();
  const springTasks = new Map();
  let springFrame = 0;
  let springLast = 0;
  // Negative infinity means the first eligible interaction is never throttled.
  let lastVisualAt = Number.NEGATIVE_INFINITY;
  let lastLetteringAt = Number.NEGATIVE_INFINITY;

  const cssToken = (name, fallback) => {
    const value = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    return value && CSS.supports('color', value) ? value : fallback;
  };
  const projectPalette = () => ({
    fill: '#f5f5f7',
    shade: '#82b9ef',
    line: '#0071e3',
    accent: cssToken('--blue', '#2997ff'),
    ink: cssToken('--text', '#f5f5f7'),
    sfx: [cssToken('--blue', '#2997ff'), '#f5f5f7'],
  });

  function controlMeta(button) {
    if (!button || button.tagName !== 'BUTTON') return null;
    if (button.id === 'replay-hero') return { study: 'top', action: 'replay' };
    if (button.id === 'pause-toggle') return { study: 'top', action: 'pause' };
    if (button.id === 'palette-toggle') return { study: 'top', action: 'palette' };
    const match = button.id.match(/^(.*)-(replay|pause|palette)$/);
    return match ? { study: match[1], action: match[2] } : null;
  }

  function activeStudyPalette(study) {
    const box = document.getElementById(`${study}-swatches`);
    if (!box) return null;
    const colors = [...box.querySelectorAll('i')]
      .slice(0, 3)
      .map((item) => item.style.backgroundColor || getComputedStyle(item).backgroundColor)
      .filter((value) => value && CSS.supports('color', value));
    return colors.length === 3 ? colors : null;
  }

  function applyPalette(study) {
    const colors = activeStudyPalette(study);
    if (!colors) {
      Object.assign(fx.P, projectPalette());
      return;
    }
    const [deep, mid, light] = colors;
    Object.assign(fx.P, {
      fill: light,
      shade: mid,
      line: deep,
      accent: mid,
      ink: deep,
      sfx: [mid, deep],
    });
  }

  function getPoint(button, offsetX = 10) {
    const point = fx.at(button, 1, 0.5);
    if (!Number.isFinite(point.x) || !Number.isFinite(point.y)) return null;
    return { x: point.x + offsetX, y: point.y };
  }

  // One transient manager serves every Replay control; the native transform is never overwritten.
  function animateSprings(now) {
    springFrame = 0;
    if (motion.matches || fx.calm) {
      clearSprings();
      return;
    }
    const dt = Math.min(0.034, Math.max(0, (now - springLast) / 1000));
    springLast = now;
    for (const [button, task] of springTasks) {
      if (!button.isConnected) {
        springTasks.delete(button);
        continue;
      }
      const sx = task.x.step(dt);
      const sy = task.y.step(dt);
      button.style.scale = `${sx.toFixed(4)} ${sy.toFixed(4)}`;
      const settled = Math.abs(sx - 1) < 0.001 && Math.abs(task.x.v) < 0.01 &&
        Math.abs(sy - 1) < 0.001 && Math.abs(task.y.v) < 0.01;
      if (settled) {
        button.style.scale = task.originalScale;
        springTasks.delete(button);
      }
    }
    if (springTasks.size && !motion.matches && !fx.calm) {
      springFrame = requestAnimationFrame(animateSprings);
    }
  }

  function kickSpring(button) {
    if (motion.matches || fx.calm || !('scale' in button.style)) return;
    const previous = springTasks.get(button);
    if (previous) {
      previous.x.x = 1.026; previous.x.v = 0; previous.x.to = 1;
      previous.y.x = 0.978; previous.y.v = 0; previous.y.to = 1;
    } else {
      const x = new fx.Spring(1.026, 480, 20);
      const y = new fx.Spring(0.978, 500, 21);
      x.to = 1; y.to = 1;
      springTasks.set(button, { x, y, originalScale: button.style.scale });
    }
    if (!springFrame) {
      springLast = performance.now();
      springFrame = requestAnimationFrame(animateSprings);
    }
  }

  function clearSprings() {
    if (springFrame) cancelAnimationFrame(springFrame);
    springFrame = 0;
    for (const [button, task] of springTasks) {
      if (button.isConnected) button.style.scale = task.originalScale;
    }
    springTasks.clear();
  }

  function playReplay(button, study) {
    const point = getPoint(button, 36);
    if (!point) return;
    kickSpring(button);
    fx.burst(point.x, point.y - 1, { r: 19, spikes: 8, life: 0.58 });
    fx.puff(point.x + 6, point.y - 10, { n: 3, size: 4.5, vy: -5, life: 0.68, spread: 0.5 });

    // The hero replay receives the signature word; secondary study replays remain visual-only.
    const now = performance.now();
    if (button.id === 'replay-hero' && now - lastLetteringAt >= 900) {
      const letteringX = point.x + 36;
      if (letteringX + 28 < window.scrollX + window.innerWidth) {
        fx.sfx('don', letteringX, point.y - 17, {
          size: 32, life: 0.82, col: fx.P.sfx[0], edge: fx.P.sfx[1],
        });
        lastLetteringAt = now;
      }
    }
  }

  function playPalette(button) {
    const point = getPoint(button, 9);
    if (!point) return;
    fx.ring(point.x, point.y, { rx: 20, ry: 9, life: 0.54, w: 1.9 });
    fx.kira(point.x + 14, point.y - 9, { r: 5.5, life: 0.52, col: fx.P.fill });
  }

  function playPause(button, paused) {
    const bounds = fx.at(button, 0.5, paused ? 0.5 : 0);
    if (!Number.isFinite(bounds.x) || !Number.isFinite(bounds.y)) return;
    if (paused) {
      fx.wob(bounds.x, bounds.y, { dir: 1, r: 8, life: 0.5 });
      fx.ring(bounds.x, bounds.y, { rx: 14, ry: 8, life: 0.48, w: 1.6 });
    } else {
      const x = bounds.x;
      const y = bounds.y - 7;
      fx.lines(x, y, { n: 4, dir: -Math.PI / 2, len: 18, spread: 9, life: 0.45 });
      fx.ticks(x + 10, y - 5, { n: 3, r: 7, len: 4, dir: -Math.PI / 2, life: 0.42, fan: 0.32 });
    }
  }

  function onControlClick(event) {
    const button = event.target instanceof Element ? event.target.closest('button') : null;
    const meta = controlMeta(button);
    if (!meta || button.disabled || motion.matches || fx.calm) return;

    const now = performance.now();
    const previous = lastByButton.get(button);
    if ((previous !== undefined && now - previous < 190) || now - lastVisualAt < 90) return;
    lastByButton.set(button, now);
    lastVisualAt = now;

    try {
      applyPalette(meta.study);
      if (meta.action === 'replay') {
        playReplay(button, meta.study);
      } else if (meta.action === 'palette') {
        playPalette(button);
      } else {
        playPause(button, button.getAttribute('aria-pressed') === 'true');
      }
    } catch (_) {
      // Sakuga is decorative: an effect error must never interrupt the native action.
      clearSprings();
    }
  }

  if (typeof motion.addEventListener === 'function') {
    motion.addEventListener('change', (event) => {
      if (event.matches) clearSprings();
    });
  } else if (typeof motion.addListener === 'function') {
    motion.addListener((event) => { if (event.matches) clearSprings(); });
  }
  window.addEventListener('pagehide', clearSprings, { once: true });
  document.addEventListener('click', onControlClick);
})();
