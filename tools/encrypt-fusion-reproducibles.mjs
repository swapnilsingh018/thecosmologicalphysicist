#!/usr/bin/env node
// Encrypt Fusion HELIX-FCI-3D CAD, C++17 4-Physics MHD/Adjoint Solver,
// GaugeCurl-FNO Trainer, and STLs into assets/private/fusion_reproducibles.bin.
import { randomBytes, pbkdf2Sync, createCipheriv, createHash } from 'node:crypto';
import { readFileSync, writeFileSync, mkdirSync, existsSync, statSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import readline from 'node:readline';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT_DIR = join(ROOT, 'assets', 'private');
const OUT_FILE = join(OUT_DIR, 'fusion_reproducibles.bin');

const ARTIFACTS = [
  { id: 'cad_cpp', path: 'fusion-mhd/cad/helix_fci_cad.cpp', name: 'helix_fci_cad.cpp', kind: 'C++17 CAD Kernel', mime: 'text/plain;charset=utf-8', text: true, desc: 'HELIX-FCI-3D braided auxetic-chevron FCI manifold & 6-tet STL synthesizer.' },
  { id: 'solver_cpp', path: 'fusion-mhd/solver/mhd_thermo_elastic_solver.cpp', name: 'mhd_thermo_elastic_solver.cpp', kind: 'C++17 4-Physics + Adjoint', mime: 'text/plain;charset=utf-8', text: true, desc: 'Coupled MHD NS + Electric Potential Poisson + Neutron DPA Energy + Plane-Strain Elasticity + Adjoint optimizer.' },
  { id: 'vv_py', path: 'fusion-mhd/scripts/run_mhd_vv_doe.py', name: 'run_mhd_vv_doe.py', kind: 'Python V&V + Economics', mime: 'text/plain;charset=utf-8', text: true, desc: 'Analytical Hartmann/Timoshenko verification, Roache GCI, B0/DPA sweeps, Economics & 108-case DoE.' },
  { id: 'ml_py', path: 'fusion-mhd/scripts/train_gauge_fno.py', name: 'train_gauge_fno.py', kind: 'PyTorch GaugeCurl-FNO', mime: 'text/plain;charset=utf-8', text: true, desc: 'Helmholtz-Gauge Curl-Potential Spectral Operator vs Baseline-ResUNet + 9D OOD gate.' },
  { id: 'exp_py', path: 'fusion-mhd/scripts/export_mhd_bundle.py', name: 'export_mhd_bundle.py', kind: 'Python Bundle Exporter', mime: 'text/plain;charset=utf-8', text: true, desc: 'Exports verified STL facet samples, 4-physics fields & SciML showcase JSON.' },
  { id: 'fci_stl', path: 'fusion-mhd/data/helix_fci_core.stl', name: 'helix_fci_core.stl', kind: 'HELIX-FCI Core STL (248k Tris)', mime: 'application/octet-stream', text: false, desc: 'Watertight binary STL of the novel braided auxetic-chevron dielectric FCI manifold.' },
  { id: 'ml_pt', path: 'fusion-mhd/data/ml_checkpoints.pt', name: 'ml_checkpoints.pt', kind: 'PyTorch Checkpoints (.pt)', mime: 'application/octet-stream', text: false, desc: 'Trained GaugeCurl-FNO (517,546p) & Baseline-UNet (394,182p) model weights.' },
];

function askHidden(question) {
  return new Promise(resolve => {
    const rl = readline.createInterface({ input: process.stdin, output: process.stdout, terminal: true });
    const write = rl._writeToOutput.bind(rl);
    rl._writeToOutput = s => write(s.startsWith(question) ? s : (s.length ? '*' : ''));
    rl.question(question, answer => { rl.close(); process.stdout.write('\n'); resolve(answer); });
  });
}

async function main() {
  const password = process.env.FUSION_PASSWORD || await askHidden('Enter Fusion Vault password (min 10 chars, stays local): ');
  if (!password || password.length < 10) { console.error('Password must be >= 10 chars.'); process.exit(1); }
  if (!process.env.FUSION_PASSWORD) {
    const confirm = await askHidden('Confirm password: ');
    if (confirm !== password) { console.error('Passwords do not match.'); process.exit(1); }
  }
  const entries = [];
  for (const item of ARTIFACTS) {
    const full = join(ROOT, item.path);
    if (!existsSync(full)) { console.warn(`Skipping missing: ${item.path}`); continue; }
    const raw = readFileSync(full);
    const sha256 = createHash('sha256').update(raw).digest('hex');
    const st = statSync(full);
    entries.push({
      id: item.id, name: item.name, kind: item.kind, mime: item.mime, desc: item.desc,
      sizeBytes: st.size, sha256, isText: item.text,
      content: item.text ? raw.toString('utf8') : raw.toString('base64')
    });
    console.log(`  + Packed ${item.name} (${(st.size / 1024).toFixed(1)} KB)`);
  }
  const gz = gzipSync(Buffer.from(JSON.stringify({ version: 1, files: entries }), 'utf8'), { level: 9 });
  const salt = randomBytes(16), iv = randomBytes(12);
  const key = pbkdf2Sync(password, salt, 310000, 32, 'sha256');
  const cipher = createCipheriv('aes-256-gcm', key, iv);
  const encrypted = Buffer.concat([cipher.update(gz), cipher.final(), cipher.getAuthTag()]);
  mkdirSync(OUT_DIR, { recursive: true });
  writeFileSync(OUT_FILE, Buffer.concat([salt, iv, encrypted]));
  console.log(`\nEncrypted ${entries.length} artifacts -> assets/private/fusion_reproducibles.bin (${(statSync(OUT_FILE).size / (1024 * 1024)).toFixed(2)} MB)`);
}
main();
