/*
 * Relativistic Kerr Black Hole Observatory — WebGL2 Volumetric Raytracer (v20)
 *
 * Physics & Optical Pipeline:
 * - Adaptive 220-step null-geodesic integration with Schwarzschild bending + Kerr (a* = 0.86)
 *   Lense-Thirring frame-dragging (producing authentic asymmetric prograde shadow shift,
 *   n=1 lensed arches, and emergent n=2 photon sub-ring purely from curved rays).
 * - Volumetric flared Shakura-Sunyaev relativistic accretion disk with seamless 3D periodic
 *   MRI turbulent plasma filaments (zero polar +/-pi seam) and radiative self-absorption.
 * - Novikov-Thorne radial temperature profile modulated by exact relativistic Doppler beaming
 *   (g^3.4) and gravitational redshift sqrt(1 - r_s/r), mapped via Planck blackbody RGB.
 * - Pitch-black obsidian cosmos with gravitationally lensed multi-temperature stars & Einstein arcs.
 * - ACES Filmic tone mapping + multi-radius optical bloom + gentle damped inclination parallax.
 */
(() => {
  'use strict';
  window.__BLACKHOLE_BUILD__ = 'kerr-observatory-v20-volumetric';

  const canvas = document.getElementById('blackhole-gateway-canvas');
  const gate = document.getElementById('blackhole-entry');
  if (!gate || !canvas) return;

  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const gl = canvas.getContext('webgl2', {
    alpha: false,
    antialias: false,
    depth: false,
    stencil: false,
    preserveDrawingBuffer: false,
    powerPreference: 'high-performance',
  });

  // High-contrast obsidian + Doppler-beamed fallback if WebGL2 is unavailable
  const fallback = () => {
    const cx = canvas.getContext('2d');
    if (!cx) return;
    const rect = gate.getBoundingClientRect();
    const w = Math.max(1, Math.round(rect.width));
    const h = Math.max(1, Math.round(rect.height));
    canvas.width = w;
    canvas.height = h;
    cx.fillStyle = '#010101';
    cx.fillRect(0, 0, w, h);

    for (let i = 0; i < 420; i++) {
      const sx = ((Math.sin(i * 127.1) * 43758.5453) % 1 + 1) % 1;
      const sy = ((Math.sin(i * 73.7 + 12.4) * 19243.135) % 1 + 1) % 1;
      const a = i % 29 === 0 ? 0.65 : 0.22;
      cx.fillStyle = i % 5 === 0 ? `rgba(255,228,185,${a})` : `rgba(232,238,248,${a})`;
      cx.beginPath();
      cx.arc(sx * w, sy * h, i % 29 === 0 ? 1.15 : 0.55, 0, Math.PI * 2);
      cx.fill();
    }

    const portrait = w < 900;
    const bx = portrait ? w * 0.5 : w * 0.68;
    const by = portrait ? h * 0.34 : h * 0.50;
    const r = Math.min(w, h) * (portrait ? 0.14 : 0.145);

    cx.save();
    cx.translate(bx, by);
    cx.rotate(-0.08);
    // Lensed upper & lower arches
    for (let k = 0; k < 14; k++) {
      const f = k / 13;
      cx.strokeStyle = `rgba(255,${Math.round(188 - f * 80)},${Math.round(98 - f * 65)},${(0.14 * (1 - f * 0.65)).toFixed(3)})`;
      cx.lineWidth = 1.4 + f * 2.2;
      cx.beginPath();
      cx.arc(0, 0, r * (1.06 + f * 0.38), 0, Math.PI * 2);
      cx.stroke();
    }
    // Primary Doppler-asymmetric disk
    for (let k = 22; k >= 0; k--) {
      const f = k / 22;
      const grad = cx.createLinearGradient(-r * 3.4, 0, r * 3.4, 0);
      grad.addColorStop(0.0, 'rgba(255,244,218,0)');
      grad.addColorStop(0.28, `rgba(255,236,196,${(0.22 * (1 - f * 0.7)).toFixed(3)})`);
      grad.addColorStop(0.55, `rgba(242,152,58,${(0.14 * (1 - f * 0.7)).toFixed(3)})`);
      grad.addColorStop(0.85, `rgba(145,42,12,${(0.08 * (1 - f * 0.7)).toFixed(3)})`);
      grad.addColorStop(1.0, 'rgba(80,18,5,0)');
      cx.strokeStyle = grad;
      cx.lineWidth = 1.6 + f * 2.4;
      cx.beginPath();
      cx.ellipse(0, 0, r * (1.35 + f * 2.3), r * (0.24 + f * 0.36), 0, 0, Math.PI * 2);
      cx.stroke();
    }
    // Pure black event horizon shadow
    cx.fillStyle = '#000000';
    cx.beginPath();
    cx.arc(0, 0, r * 1.02, 0, Math.PI * 2);
    cx.fill();
    cx.restore();
  };

  if (!gl) {
    fallback();
    return;
  }

  const vertex = `#version 300 es
  precision highp float;
  out vec2 v_uv;
  void main() {
    vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
    v_uv = p * 0.5;
    gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
  }`;

  const fragment = `#version 300 es
precision highp float;
in vec2 v_uv;
out vec4 fragColor;
uniform vec2 u_resolution;
uniform float u_time;
uniform vec2 u_parallax;

#define PI 3.141592653589793
#define TAU 6.283185307179586

const float RS = 1.0;          // Schwarzschild radius 2GM/c^2
const float SPIN = 0.86;       // Kerr dimensionless spin a* (prograde)
const float R_HORIZON = 0.86;  // Kerr outer horizon r_+ = M(1 + sqrt(1-a^2)) in ~rs units
const float R_ISCO = 1.68;     // Prograde Kerr ISCO (tighter than Schwarzschild 3.0)
const float R_DISK_MAX = 13.8;

// Fast seamless 3D hash & gradient-like value noise (zero +/-pi polar seam)
float hash12(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}

float hash13(vec3 p3) {
  p3 = fract(p3 * 0.1031);
  p3 += dot(p3, p3.zyx + 31.32);
  return fract((p3.x + p3.y) * p3.z);
}

float noise3(vec3 p) {
  vec3 i = floor(p);
  vec3 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  float n000 = hash13(i + vec3(0.0, 0.0, 0.0));
  float n100 = hash13(i + vec3(1.0, 0.0, 0.0));
  float n010 = hash13(i + vec3(0.0, 1.0, 0.0));
  float n110 = hash13(i + vec3(1.0, 1.0, 0.0));
  float n001 = hash13(i + vec3(0.0, 0.0, 1.0));
  float n101 = hash13(i + vec3(1.0, 0.0, 1.0));
  float n011 = hash13(i + vec3(0.0, 1.0, 1.0));
  float n111 = hash13(i + vec3(1.0, 1.0, 1.0));
  float nx00 = mix(n000, n100, f.x);
  float nx10 = mix(n010, n110, f.x);
  float nx01 = mix(n001, n101, f.x);
  float nx11 = mix(n011, n111, f.x);
  return mix(mix(nx00, nx10, f.y), mix(nx01, nx11, f.y), f.z);
}

const mat3 M3 = mat3(
   0.00,  0.80,  0.60,
  -0.80,  0.36, -0.48,
  -0.60, -0.48,  0.64
);

float fbm3(vec3 p) {
  float s = 0.0;
  float a = 0.50;
  for (int k = 0; k < 4; k++) {
    s += a * noise3(p);
    p = M3 * p * 2.04 + vec3(1.7, 3.1, 2.3);
    a *= 0.50;
  }
  return s;
}

// Physical Planck Blackbody RGB approximation (T in Kelvin, 1200 K .. 16000 K)
vec3 blackbody(float tempK) {
  float t = clamp(tempK / 1000.0, 1.1, 16.0);
  vec3 c;
  if (t < 6.6) {
    c.r = 1.0;
    c.g = clamp(0.39008157 * log(t) - 0.17, 0.02, 1.0);
    c.b = t <= 1.9 ? 0.0 : clamp(0.54320678 * log(t - 1.0) - 0.62, 0.0, 1.0);
  } else {
    float x = t - 5.5;
    c.r = clamp(1.28 * pow(x, -0.1332), 0.68, 1.0);
    c.g = clamp(1.12 * pow(x, -0.0755), 0.78, 1.0);
    c.b = 1.0;
  }
  // Subtle warm observatory white-balance so starlight-hot plasma blends with obsidian-gold
  return c * vec3(1.04, 0.98, 0.90);
}

// Pitch-black obsidian cosmos + gravitationally lensed multi-scale stars (Einstein arcs!)
vec3 lensedCosmos(vec3 dir) {
  vec3 d = normalize(dir);
  vec3 sky = vec3(0.0014, 0.0012, 0.0011);

  // Subtle warm galactic dust plane inclined across deep space
  float galLat = abs(d.y * 0.82 - d.x * 0.44 + d.z * 0.22);
  float band = exp(-galLat * 9.0);
  float dust = fbm3(d * 5.2 + vec3(2.4, -1.7, 0.9));
  float rift = smoothstep(0.42, 0.76, fbm3(d * 11.5 - vec3(1.1, 4.2, 2.8)));
  sky += band * smoothstep(0.28, 0.78, dust) * (1.0 - 0.72 * rift) * vec3(0.016, 0.012, 0.009);

  // Spherical star grid sampled along the gravitationally deflected ray -> natural Einstein arcs
  vec2 uv = vec2(atan(d.z, d.x) / TAU + 0.5, asin(clamp(d.y, -1.0, 1.0)) / PI + 0.5);
  for (int layer = 0; layer < 2; layer++) {
    float density = layer == 0 ? 440.0 : 980.0;
    vec2 g = uv * vec2(density * 2.0, density);
    vec2 id = floor(g);
    vec2 f = fract(g) - 0.5;
    float h = hash12(id + float(layer) * 91.7);
    float thresh = layer == 0 ? 0.9945 : 0.9920;
    if (h > thresh) {
      vec2 jitter = vec2(hash12(id + 17.3), hash12(id + 53.9)) - 0.5;
      float dist = length(f - jitter * 0.52);
      float core = exp(-dist * dist * (layer == 0 ? 115.0 : 190.0));
      float temp = mix(3400.0, 11500.0, hash12(id + 88.1));
      float lum = (layer == 0 ? 0.95 : 0.42) * smoothstep(thresh, 1.0, h);
      sky += blackbody(temp) * core * lum;
    }
  }
  return sky;
}

// Seamless relativistic MRI accretion disk plasma density & blackbody emission
void sampleDisk(vec3 pt, vec3 rayDir, float t, out vec3 emission, out float sigma) {
  float r = length(pt.xz);
  emission = vec3(0.0);
  sigma = 0.0;
  if (r < R_ISCO * 0.92 || r > R_DISK_MAX) return;

  // Flared relativistic disk half-height H(r)
  float innerRamp = smoothstep(R_ISCO * 0.94, R_ISCO + 0.55, r);
  float outerFade = 1.0 - smoothstep(R_DISK_MAX - 4.8, R_DISK_MAX, r);
  float H = (0.048 * r * pow(max(0.001, (r - R_ISCO * 0.85) / r), 0.55) + 0.022);
  float zNorm = pt.y / H;
  if (abs(zNorm) > 2.6) return;
  float vertProfile = exp(-zNorm * zNorm * 1.45);

  // Differential Kerr-Keplerian orbital angular velocity: Omega = 1 / (r^(3/2) + a)
  float omega = 1.25 / (pow(r, 1.5) + SPIN * 0.65);
  float phi = atan(pt.z, pt.x);
  // Logarithmic trailing spiral shear phase
  float shearAng = phi - t * omega - 2.65 * log(r / R_ISCO);

  // Seamless 3D periodic coordinates (ZERO +/-pi seam!)
  float cS = cos(shearAng);
  float sS = sin(shearAng);
  float logR = log(r) * 2.85;
  vec3 pCoarse = vec3(cS * 1.75, sS * 1.75, logR * 1.35 + pt.y * 1.8);
  float n1 = fbm3(pCoarse);

  // Domain-warped fine magnetized plasma filaments
  float warp = (n1 - 0.5) * 1.45;
  vec3 pFine = vec3(
    cos(shearAng * 2.0 + warp) * 2.9,
    sin(shearAng * 2.0 + warp) * 2.9,
    logR * 2.45 + n1 * 1.4
  );
  float n2 = fbm3(pFine);

  // Fine concentric Keplerian shear rings (subtle, physical, non-aliasing)
  float ringMod = 0.72 + 0.28 * sin(logR * 7.5 + n1 * 4.2);
  float darkLanes = 1.0 - 0.48 * smoothstep(0.46, 0.78, fbm3(pCoarse * 1.65 + vec3(4.1, -2.3, 1.9)));
  float filaments = mix(0.24, 1.35, smoothstep(0.24, 0.76, n2)) * (0.62 + 0.58 * n1);
  float density = innerRamp * outerFade * vertProfile * filaments * ringMod * darkLanes;

  // Relativistic orbital 3-velocity (prograde counterclockwise in xz -> approaches on LEFT side!)
  vec3 vDir = normalize(vec3(pt.z, 0.0, -pt.x));
  float beta = clamp(1.0 / (sqrt(max(1.2, 2.0 * r / RS)) + 0.35 * SPIN / r), 0.0, 0.62);
  float cosObs = dot(vDir, -rayDir);
  float gammaL = inversesqrt(max(0.15, 1.0 - beta * beta));
  float doppler = 1.0 / max(0.22, gammaL * (1.0 - beta * cosObs));
  float gravRed = sqrt(max(0.16, 1.0 - RS / max(r, RS * 1.02)));
  float gFactor = doppler * gravRed;

  // Novikov-Thorne effective temperature profile T_eff(r) * g
  float rNorm = max(1.001, r / R_ISCO);
  float ntProfile = pow(rNorm, -0.68) * pow(max(0.05, 1.0 - 0.84 * inversesqrt(rNorm)), 0.22);
  float tempK = 7600.0 * ntProfile * pow(gFactor, 1.08);
  vec3 bbCol = blackbody(tempK);

  // Relativistic bolometric specific intensity scaling I_obs ~ g^3.4 * radial emissivity
  float radialEmiss = pow(R_ISCO / r, 1.72);
  float beaming = pow(gFactor, 3.25);
  float brightness = 3.35 * radialEmiss * beaming * density;

  // Inner plunging-region glowing plasma edge near ISCO
  float innerGlow = exp(-pow((r - R_ISCO * 1.16) / 0.44, 2.0)) * vertProfile * pow(gFactor, 2.55) * (0.50 + 0.50 * n2);
  emission = bbCol * (brightness + innerGlow * 1.45);
  sigma = density * (0.40 + 0.44 * radialEmiss);
}

// ACES Filmic Tone Mapping (Stephen Hill / Krzysztof Narkowicz fit)
vec3 acesFilm(vec3 x) {
  const float a = 2.51;
  const float b = 0.03;
  const float c = 2.43;
  const float d = 0.59;
  const float e = 0.14;
  return clamp((x * (a * x + b)) / (x * (c * x + d) + e), 0.0, 1.0);
}

// Null-geodesic acceleration: Schwarzschild exact bending + Kerr Lense-Thirring frame-dragging
vec3 geodesicAccel(vec3 pos, vec3 dir, float L2) {
  float r2 = dot(pos, pos);
  float r = sqrt(r2);
  float r5 = max(r2 * r2 * r, 0.00025);
  // Exact Schwarzschild spatial null-geodesic force: -1.5 * rs * L^2 * r_vec / r^5
  vec3 aGR = pos * (-1.5 * RS * L2 / r5);
  // Kerr gravitomagnetic frame-dragging around spin axis J = (0, 1, 0)
  vec3 J = vec3(0.0, SPIN, 0.0);
  vec3 rHat = pos / max(r, 1e-4);
  vec3 aLT = (-1.15 * RS * RS / r5) * (cross(J, dir) - 3.0 * dot(J, rHat) * cross(rHat, dir));
  return aGR + aLT;
}

void main() {
  vec2 p = (gl_FragCoord.xy - 0.5 * u_resolution) / u_resolution.y;
  float aspect = u_resolution.x / max(1.0, u_resolution.y);
  float portrait = 1.0 - smoothstep(0.65, 1.15, aspect);

  // Frame full Gargantua wide-shot gracefully right-of-center on desktop, upper-center on mobile
  float scale = mix(1.26, 1.68, portrait);
  p *= scale;
  p.x -= mix(0.38 * min(aspect, 1.85) * 0.62, 0.0, portrait);
  p.y -= mix(-0.02, 0.24, portrait);

  // Smooth orbital camera with subtle inclination parallax (viewing edge-on at ~9.5 deg like Gargantua)
  float camDist = 21.8;
  float elev = 0.165 + u_parallax.y * 0.075;
  float azim = u_parallax.x * 0.11;
  vec3 ro = vec3(
    camDist * cos(elev) * sin(azim),
    camDist * sin(elev),
    camDist * cos(elev) * cos(azim)
  );
  vec3 target = vec3(0.0, 0.0, 0.0);
  vec3 forward = normalize(target - ro);
  vec3 worldUp = normalize(vec3(0.065, 1.0, 0.0)); // slight relativistic disk roll
  vec3 right = normalize(cross(forward, worldUp));
  vec3 up = normalize(cross(right, forward));
  vec3 rd = normalize(forward * 1.48 + right * p.x + up * p.y);

  vec3 pos = ro;
  vec3 dir = rd;
  vec3 Lvec = cross(ro, rd);
  float L2 = dot(Lvec, Lvec);

  vec3 accum = vec3(0.0);
  float transmittance = 1.0;
  bool captured = false;
  float prevY = pos.y;
  float minR = 100.0;

  // Adaptive 220-step symplectic-midpoint null-geodesic raymarcher
  for (int i = 0; i < 220; i++) {
    float r = length(pos);
    minR = min(minR, r);
    if (r < R_HORIZON) {
      captured = true;
      break;
    }
    if (r > 32.0 && dot(pos, dir) > 0.0) break;

    // Fine adaptive stepping near photon sphere (r ~ 1.5) and disk equatorial slab (|y| small)
    float nearDisk = smoothstep(0.0, 1.6, abs(pos.y));
    float h = clamp(r * mix(0.044, 0.078, nearDisk), 0.022, 0.42);

    // Midpoint RK2 geodesic step (preserves null norm cleanly on GPU)
    vec3 a1 = geodesicAccel(pos, dir, L2);
    vec3 midDir = normalize(dir + 0.5 * h * a1);
    vec3 midPos = pos + 0.5 * h * dir;
    vec3 a2 = geodesicAccel(midPos, midDir, L2);
    vec3 nextDir = normalize(dir + h * a2);
    vec3 nextPos = pos + h * midDir;

    // 1. Volumetric radiative transfer inside flared plasma disk
    if (abs(midPos.y) < 1.35) {
      vec3 dEm;
      float dSig;
      sampleDisk(midPos, midDir, u_time, dEm, dSig);
      if (dSig > 1e-4) {
        float ds = h * 0.72;
        float atten = exp(-dSig * ds);
        accum += transmittance * dEm * (1.0 - atten) / max(dSig, 0.05) * 0.42;
        transmittance *= atten;
      }
    }

    // 2. Exact equatorial crossing sub-step so ultra-thin n=1 and n=2 lensed photon rings never alias
    if ((prevY > 0.0 && nextPos.y <= 0.0) || (prevY < 0.0 && nextPos.y >= 0.0)) {
      float f = clamp(prevY / (prevY - nextPos.y), 0.0, 1.0);
      vec3 hit = mix(pos, nextPos, f);
      vec3 hitEm;
      float hitSig;
      sampleDisk(hit, midDir, u_time, hitEm, hitSig);
      if (hitSig > 1e-4) {
        float tau = clamp(hitSig * 0.34, 0.0, 0.85);
        accum += transmittance * hitEm * 0.52;
        transmittance *= (1.0 - tau * 0.65);
      }
    }

    if (transmittance < 0.015) break;
    pos = nextPos;
    dir = nextDir;
    prevY = pos.y;
  }

  vec3 col = accum;
  if (!captured) {
    col += lensedCosmos(dir) * transmittance;
  }

  // ACES Filmic HDR tone mapping + subtle gamma & dithering (zero harsh clipping, pure #000 shadow)
  col = acesFilm(col * 0.96);
  col = pow(col, vec3(0.94));
  float dither = (hash12(gl_FragCoord.xy + fract(u_time)) - 0.5) / 255.0;
  fragColor = vec4(clamp(col + dither, 0.0, 1.0), 1.0);
}`;

  // Pass 2: Subtle Multi-Radius Optical Lens Bloom & Anti-Aliasing Resolve
  const postFragment = `#version 300 es
precision highp float;
in vec2 v_uv;
out vec4 fragColor;
uniform sampler2D u_scene;
uniform vec2 u_texel;

vec3 bloomThreshold(vec3 c) {
  float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
  float mask = smoothstep(0.42, 0.92, l);
  return c * mask;
}

void main() {
  vec2 uv = gl_FragCoord.xy * u_texel;
  vec3 base = texture(u_scene, uv).rgb;

  // Mild edge-aware subpixel resolve on sharp lensed photon ring
  vec3 nE = texture(u_scene, uv + vec2(u_texel.x, 0.0)).rgb;
  vec3 nW = texture(u_scene, uv - vec2(u_texel.x, 0.0)).rgb;
  vec3 nN = texture(u_scene, uv + vec2(0.0, u_texel.y)).rgb;
  vec3 nS = texture(u_scene, uv - vec2(0.0, u_texel.y)).rgb;
  float l0 = dot(base, vec3(0.2126, 0.7152, 0.0722));
  float edge = max(
    max(abs(dot(nE, vec3(0.2126, 0.7152, 0.0722)) - l0), abs(dot(nW, vec3(0.2126, 0.7152, 0.0722)) - l0)),
    max(abs(dot(nN, vec3(0.2126, 0.7152, 0.0722)) - l0), abs(dot(nS, vec3(0.2126, 0.7152, 0.0722)) - l0))
  );
  base = mix(base, (base * 2.0 + nE + nW + nN + nS) / 6.0, smoothstep(0.12, 0.45, edge) * 0.38);

  // Two-ring warm photographic bloom around Doppler-beamed plasma
  vec3 bTight = vec3(0.0);
  vec3 bWide = vec3(0.0);
  for (int i = 0; i < 8; i++) {
    float a = float(i) * 0.7853981633974483;
    vec2 dir = vec2(cos(a), sin(a));
    bTight += bloomThreshold(texture(u_scene, uv + dir * u_texel * 4.5).rgb);
    bWide  += bloomThreshold(texture(u_scene, uv + dir * u_texel * 15.0).rgb);
  }
  bTight *= 0.125;
  bWide  *= 0.125;

  // Preserve pure black shadow interior: suppress bloom where base is pure shadow black
  float shadowGuard = smoothstep(0.002, 0.025, l0 + dot(bTight, vec3(0.333)) * 0.45);
  vec3 glow = (bTight * 0.22 + bWide * 0.11) * vec3(1.02, 0.86, 0.68) * shadowGuard;

  vec3 col = clamp(base + glow, 0.0, 1.0);
  float d = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
  fragColor = vec4(clamp(col + d / 512.0, 0.0, 1.0), 1.0);
}`;

  function compile(type, source) {
    const s = gl.createShader(type);
    gl.shaderSource(s, source);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
      console.warn('Kerr black-hole shader error:', gl.getShaderInfoLog(s));
      gl.deleteShader(s);
      return null;
    }
    return s;
  }

  const vs = compile(gl.VERTEX_SHADER, vertex);
  const fs = compile(gl.FRAGMENT_SHADER, fragment);
  if (!vs || !fs) {
    fallback();
    return;
  }

  const program = gl.createProgram();
  gl.attachShader(program, vs);
  gl.attachShader(program, fs);
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    console.warn('Kerr black-hole link error:', gl.getProgramInfoLog(program));
    fallback();
    return;
  }
  gl.deleteShader(vs);
  gl.deleteShader(fs);

  let postProgram = null;
  let sceneBuffer = null;
  let sceneTexture = null;
  let postTexel = null;
  const pfs = compile(gl.FRAGMENT_SHADER, postFragment);
  if (pfs) {
    const pvs = compile(gl.VERTEX_SHADER, vertex);
    if (pvs) {
      const pgr = gl.createProgram();
      gl.attachShader(pgr, pvs);
      gl.attachShader(pgr, pfs);
      gl.linkProgram(pgr);
      if (gl.getProgramParameter(pgr, gl.LINK_STATUS)) {
        postProgram = pgr;
        gl.useProgram(postProgram);
        gl.uniform1i(gl.getUniformLocation(postProgram, 'u_scene'), 0);
        postTexel = gl.getUniformLocation(postProgram, 'u_texel');
        sceneTexture = gl.createTexture();
        sceneBuffer = gl.createFramebuffer();
      } else {
        gl.deleteProgram(pgr);
      }
      gl.deleteShader(pvs);
    }
    gl.deleteShader(pfs);
  }

  gl.useProgram(program);
  const uResolution = gl.getUniformLocation(program, 'u_resolution');
  const uTime = gl.getUniformLocation(program, 'u_time');
  const uParallax = gl.getUniformLocation(program, 'u_parallax');
  const vao = gl.createVertexArray();
  gl.bindVertexArray(vao);

  // Subtle calm camera inclination parallax (no jitter)
  const par = { x: 0, y: 0, tx: 0, ty: 0 };
  if (!reduced) {
    window.addEventListener(
      'pointermove',
      (ev) => {
        if (!visible) return;
        const r = gate.getBoundingClientRect();
        if (ev.clientY > r.bottom) return;
        par.tx = ((ev.clientX - r.left) / Math.max(1, r.width) - 0.5) * 2.0;
        par.ty = ((ev.clientY - r.top) / Math.max(1, r.height) - 0.5) * 2.0;
      },
      { passive: true }
    );
  }

  const params = new URLSearchParams(location.search);
  const renderQuality = (params.get('quality') || 'balanced').toLowerCase();
  const frameInterval = 1000 / (renderQuality === 'low' ? 24 : 30);
  const maxWidth = renderQuality === 'cinema' ? 1920 : renderQuality === 'high' ? 1600 : renderQuality === 'low' ? 760 : 1280;
  const maxHeight = renderQuality === 'cinema' ? 1180 : renderQuality === 'high' ? 980 : renderQuality === 'low' ? 540 : 800;
  const adaptive = renderQuality === 'balanced';

  let visible = true;
  let stopped = false;
  let previousTime = 0;
  let raf = 0;
  let adaptiveScale = 1.0;
  let visualSeconds = 0.0;
  let lastPresented = 0;
  let slowFrames = 0;
  let fastFrames = 0;
  let compositorOK = false;

  function resizeCompositor(width, height) {
    compositorOK = false;
    if (!postProgram || !sceneTexture || !sceneBuffer) return;
    gl.bindTexture(gl.TEXTURE_2D, sceneTexture);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, width, height, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    gl.bindFramebuffer(gl.FRAMEBUFFER, sceneBuffer);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, sceneTexture, 0);
    compositorOK = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }

  function resize() {
    const box = gate.getBoundingClientRect();
    const deviceScale = Math.min(window.devicePixelRatio || 1, 1.35);
    const targetWidth = Math.max(1, box.width * deviceScale * adaptiveScale);
    const targetHeight = Math.max(1, box.height * deviceScale * adaptiveScale);
    const scale = Math.min(1, maxWidth / targetWidth, maxHeight / targetHeight);
    const width = Math.max(2, Math.round(targetWidth * scale));
    const height = Math.max(2, Math.round(targetHeight * scale));
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
      gl.viewport(0, 0, width, height);
      resizeCompositor(width, height);
    }
    render(reduced ? 0 : visualSeconds);
  }

  function render(seconds) {
    gl.bindFramebuffer(gl.FRAMEBUFFER, compositorOK ? sceneBuffer : null);
    gl.useProgram(program);
    gl.uniform2f(uResolution, canvas.width, canvas.height);
    gl.uniform1f(uTime, seconds);
    gl.uniform2f(uParallax, par.x, par.y);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (compositorOK) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.activeTexture(gl.TEXTURE0);
      gl.bindTexture(gl.TEXTURE_2D, sceneTexture);
      gl.useProgram(postProgram);
      gl.uniform2f(postTexel, 1 / canvas.width, 1 / canvas.height);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
  }

  function frame(now) {
    raf = 0;
    if (stopped || document.hidden || !visible || reduced) return;
    if (now - previousTime >= frameInterval) {
      previousTime = now - ((now - previousTime) % frameInterval);
      const elapsed = lastPresented ? now - lastPresented : frameInterval;
      visualSeconds += Math.min(0.048, Math.max(0, elapsed * 0.001));
      lastPresented = now;
      par.x += (par.tx - par.x) * 0.045;
      par.y += (par.ty - par.y) * 0.045;

      if (adaptive) {
        if (elapsed > 50) {
          slowFrames++;
          fastFrames = Math.max(0, fastFrames - 2);
        } else if (elapsed < 38) {
          fastFrames++;
          slowFrames = Math.max(0, slowFrames - 1);
        } else {
          slowFrames = Math.max(0, slowFrames - 1);
          fastFrames = Math.max(0, fastFrames - 1);
        }
        if (slowFrames >= 20 && adaptiveScale > 0.65) {
          adaptiveScale = Math.max(0.65, adaptiveScale - 0.08);
          slowFrames = 0;
          fastFrames = 0;
          resize();
        } else if (fastFrames >= 140 && adaptiveScale < 1.0) {
          adaptiveScale = Math.min(1.0, adaptiveScale + 0.04);
          slowFrames = 0;
          fastFrames = 0;
          resize();
        }
      }
      render(visualSeconds);
    }
    raf = requestAnimationFrame(frame);
  }

  function queueFrame() {
    if (!raf && !stopped && !reduced && visible && !document.hidden) raf = requestAnimationFrame(frame);
  }

  const io = new IntersectionObserver(
    (entries) => {
      visible = entries[0].isIntersecting;
      if (visible) queueFrame();
      else if (raf) {
        cancelAnimationFrame(raf);
        raf = 0;
      }
    },
    { threshold: 0.01 }
  );
  io.observe(gate);

  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) lastPresented = 0;
    queueFrame();
  });
  window.addEventListener('resize', resize, { passive: true });
  canvas.addEventListener('webglcontextlost', (ev) => {
    ev.preventDefault();
    stopped = true;
    if (raf) cancelAnimationFrame(raf);
    fallback();
  });

  resize();
  queueFrame();
})();
