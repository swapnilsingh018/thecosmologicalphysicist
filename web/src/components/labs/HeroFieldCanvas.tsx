import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';

type FieldMode = 'thermal' | 'kerr' | 'mhd';

export default function HeroFieldCanvas() {
  const mountRef = useRef<HTMLDivElement | null>(null);
  const [mode, setMode] = useState<FieldMode>('thermal');
  const modeRef = useRef<FieldMode>(mode);
  modeRef.current = mode;

  useEffect(() => {
    const el = mountRef.current;
    if (!el) return;

    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
    } catch {
      return;
    }

    const width = el.clientWidth || 520;
    const height = el.clientHeight || 300;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(width, height);
    el.innerHTML = '';
    el.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 100);
    camera.position.set(0, 3.3, 5.2);
    camera.lookAt(0, 0, 0);

    const geo = new THREE.PlaneGeometry(6.4, 6.4, 48, 48);
    geo.rotateX(-Math.PI / 2);

    const count = geo.attributes.position.count;
    const colors = new Float32Array(count * 3);
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));

    const mat = new THREE.MeshBasicMaterial({
      vertexColors: true,
      wireframe: true,
      transparent: true,
      opacity: 0.85,
    });
    const mesh = new THREE.Mesh(geo, mat);
    scene.add(mesh);

    let rafId = 0;
    let pointerX = 0;
    let pointerY = 0;

    const onPointerMove = (e: PointerEvent) => {
      const r = el.getBoundingClientRect();
      pointerX = ((e.clientX - r.left) / r.width - 0.5) * 1.4;
      pointerY = ((e.clientY - r.top) / r.height - 0.5) * 0.9;
    };
    el.addEventListener('pointermove', onPointerMove);

    const onResize = () => {
      if (!el) return;
      const w = el.clientWidth || 520;
      const h = el.clientHeight || 300;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener('resize', onResize);

    const pos = geo.attributes.position as THREE.BufferAttribute;
    const col = geo.attributes.color as THREE.BufferAttribute;
    const startTime = performance.now();

    const animate = (now: number) => {
      rafId = requestAnimationFrame(animate);
      const t = (now - startTime) * 0.001;
      const curMode = modeRef.current;

      for (let i = 0; i < count; i++) {
        const x = pos.getX(i);
        const z = pos.getZ(i);
        const r = Math.sqrt(x * x + z * z) + 0.001;
        let y = 0;

        if (curMode === 'thermal') {
          // Coupled 3D TPMS / HBM4 conjugate heat transfer wave surface
          y =
            0.48 * Math.sin(1.4 * x + t * 0.9) * Math.cos(1.4 * z - t * 0.6) +
            0.35 * Math.exp(-0.45 * r * r) * (1 + 0.18 * Math.sin(t * 2.0));
          const hot = Math.min(1, Math.max(0, (y + 0.55) / 1.35));
          col.setXYZ(i, 0.32 + 0.62 * hot, 0.45 + 0.34 * hot, 0.58 - 0.25 * hot);
        } else if (curMode === 'kerr') {
          // Relativistic Kerr ergosphere & frame-dragging spacetime funnel
          const phi = Math.atan2(z, x);
          y = -1.35 / (r + 0.55) + 0.14 * Math.sin(3 * phi - t * 1.8) * Math.exp(-0.22 * r);
          const depth = Math.min(1, Math.max(0, (-y) / 1.8));
          col.setXYZ(i, 0.66 + 0.28 * depth, 0.52 + 0.18 * (1 - depth), 0.96 - 0.52 * depth);
        } else {
          // Fusion Hartmann MHD Alfvén wave duct manifold
          y =
            0.52 * Math.tanh(2.2 * (1.8 - Math.abs(z))) * Math.cos(1.1 * x - t * 1.5) * 0.45 +
            0.22 * Math.sin(2.5 * z + t * 1.1);
          const mag = Math.min(1, Math.max(0, (y + 0.55) / 1.1));
          col.setXYZ(i, 0.24 + 0.22 * mag, 0.72 + 0.14 * mag, 0.62 + 0.32 * (1 - mag));
        }
        pos.setY(i, y);
      }

      pos.needsUpdate = true;
      col.needsUpdate = true;
      mesh.rotation.y = t * 0.14 + pointerX * 0.35;
      mesh.rotation.x = pointerY * 0.18;
      renderer.render(scene, camera);
    };
    rafId = requestAnimationFrame(animate);

    return () => {
      cancelAnimationFrame(rafId);
      el.removeEventListener('pointermove', onPointerMove);
      window.removeEventListener('resize', onResize);
      geo.dispose();
      mat.dispose();
      renderer.dispose();
    };
  }, []);

  return (
    <div className="surface-card overflow-hidden p-4">
      <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[var(--line)]">
        <div className="flex items-center gap-2">
          <span className="h-2 w-2 rounded-full bg-[var(--emerald)] animate-pulse" />
          <span className="font-mono-tech text-[11px] uppercase tracking-wider text-[var(--ink-2)]">
            Live WebGL · Three.js 0.187 Field Renderer
          </span>
        </div>
        <div className="flex items-center gap-1.5">
          {(
            [
              ['thermal', 'CHT Manifold'],
              ['kerr', 'Kerr Spacetime'],
              ['mhd', 'Hartmann MHD'],
            ] as const
          ).map(([id, label]) => (
            <button
              key={id}
              type="button"
              onClick={() => setMode(id)}
              className={`rounded-md px-2.5 py-1 text-[11px] font-mono-tech transition-colors cursor-pointer ${
                mode === id
                  ? 'bg-[var(--gold)] text-[#110f0d] font-semibold'
                  : 'border border-[var(--line)] text-[var(--ink-3)] hover:text-[var(--ink)]'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </div>
      <div
        ref={mountRef}
        aria-label="Interactive 3D WebGL multiphysics field visualization"
        className="h-[270px] sm:h-[310px] w-full cursor-grab active:cursor-grabbing"
      />
      <div className="mt-2 flex items-center justify-between text-[11px] font-mono-tech text-[var(--ink-3)]">
        <span>Move cursor to tilt field · 60 FPS GPU mesh</span>
        <a href="/studio" className="text-[var(--gold)] hover:underline">
          Launch Periastra 3D Studio →
        </a>
      </div>
    </div>
  );
}
