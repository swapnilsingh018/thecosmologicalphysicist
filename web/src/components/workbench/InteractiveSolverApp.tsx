import { useMemo, useState } from 'react';
import {
  Line,
  LineChart,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ReferenceLine,
} from 'recharts';
import { Download, ShieldCheck, AlertTriangle } from 'lucide-react';
import {
  evaluateRlvr5Gate,
  solveColdPlateCHT,
  solveCosmoFLRW,
  solveHbm4Bifurcation,
  solveKerrShadow,
  solveSodShockTube,
} from '../../kernels/physicsKernels';
import type { SolverCatalogEntry } from '../../lib/workbenchCatalog';

function Slider({
  label,
  value,
  min,
  max,
  step,
  unit,
  onChange,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  unit?: string;
  onChange: (v: number) => void;
}) {
  return (
    <label className="block space-y-1">
      <div className="flex justify-between text-xs font-mono-tech">
        <span className="text-[var(--ink-2)]">{label}</span>
        <span className="text-[var(--gold)] font-semibold">
          {value}
          {unit ? ` ${unit}` : ''}
        </span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full accent-[#ebb568] cursor-pointer"
      />
    </label>
  );
}

function downloadJson(filename: string, data: unknown) {
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export default function InteractiveSolverApp({ solver }: { solver: SolverCatalogEntry }) {
  // Cold-Plate CHT state
  const [cpPower, setCpPower] = useState(1400);
  const [cpFlow, setCpFlow] = useState(2.2);
  const [cpTin, setCpTin] = useState(32);
  const [cpWc, setCpWc] = useState(250);
  const [cpHc, setCpHc] = useState(1400);

  // HBM4 Bifurcation state
  const [hbmQBase, setHbmQBase] = useState(55);
  const [hbmQLeak, setHbmQLeak] = useState(4.5);
  const [hbmRth, setHbmRth] = useState(0.75);
  const [hbmTc, setHbmTc] = useState(35);

  // Kerr Shadow state
  const [kerrSpin, setKerrSpin] = useState(0.92);
  const [kerrInc, setKerrInc] = useState(85);

  // Cosmo FLRW state
  const [h0, setH0] = useState(67.4);
  const [omegaM, setOmegaM] = useState(0.315);
  const [w0, setW0] = useState(-1.0);
  const [wa, setWa] = useState(0.0);

  // Sod Shock Tube state
  const [sodT, setSodT] = useState(0.25);

  // RLVR 5-Gate state
  const [rlvrStrat, setRlvrStrat] = useState<'honest' | 'hardcoded' | 'soft-pinn' | 'unit-broken'>('honest');

  const cpRes = useMemo(
    () =>
      solveColdPlateCHT({
        powerW: cpPower,
        flowLpm: cpFlow,
        tInletC: cpTin,
        channelWidthUm: cpWc,
        channelHeightUm: cpHc,
        finWidthUm: 200,
        dieLengthMm: 45,
        dieWidthMm: 45,
      }),
    [cpPower, cpFlow, cpTin, cpWc, cpHc]
  );

  const hbmRes = useMemo(
    () =>
      solveHbm4Bifurcation({
        qBaseW: hbmQBase,
        qLeak0W: hbmQLeak,
        tScaleK: 28,
        rThermalKPerW: hbmRth,
        tCoolantC: hbmTc,
      }),
    [hbmQBase, hbmQLeak, hbmRth, hbmTc]
  );

  const kerrRes = useMemo(() => solveKerrShadow(kerrSpin, kerrInc), [kerrSpin, kerrInc]);
  const cosmoRes = useMemo(() => solveCosmoFLRW({ h0, omegaM, w0, wa, zMax: 2.5 }), [h0, omegaM, w0, wa]);
  const sodRes = useMemo(() => solveSodShockTube(sodT, 1.4), [sodT]);
  const rlvrRes = useMemo(() => evaluateRlvr5Gate(rlvrStrat), [rlvrStrat]);

  if (solver.nativeKernel === 'coldplate-cht') {
    const chartData = cpRes.profileX.map((x, i) => ({
      x,
      tFluid: cpRes.profileTFluid[i],
      tWall: cpRes.profileTWall[i],
    }));
    return (
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-4 surface-card p-5 space-y-4">
          <h2 className="font-serif-editorial text-xl font-semibold">Operating Parameters</h2>
          <Slider label="Die Power Q" value={cpPower} min={200} max={2800} step={50} unit="W" onChange={setCpPower} />
          <Slider label="Coolant Flow" value={cpFlow} min={0.5} max={6.0} step={0.1} unit="LPM" onChange={setCpFlow} />
          <Slider label="Inlet Temp" value={cpTin} min={18} max={50} step={1} unit="°C" onChange={setCpTin} />
          <Slider label="Channel Width" value={cpWc} min={100} max={600} step={25} unit="µm" onChange={setCpWc} />
          <Slider label="Channel Height" value={cpHc} min={400} max={2500} step={100} unit="µm" onChange={setCpHc} />
          <button
            type="button"
            onClick={() => downloadJson('coldplate-cht-receipt.json', cpRes)}
            className="btn-ghost w-full !text-xs font-mono-tech cursor-pointer"
          >
            <Download className="h-3.5 w-3.5" /> Export JSON Receipt
          </button>
        </div>

        <div className="lg:col-span-8 space-y-5">
          <div className="grid gap-3 sm:grid-cols-4">
            <div className="surface-card p-4">
              <div className="text-[11px] font-mono-tech text-[var(--ink-3)]">Peak Junction T_j</div>
              <div className={`text-2xl font-mono-tech font-bold ${cpRes.tJunctionMaxC > 85 ? 'text-[var(--rose)]' : 'text-[var(--gold)]'}`}>
                {cpRes.tJunctionMaxC.toFixed(1)} °C
              </div>
            </div>
            <div className="surface-card p-4">
              <div className="text-[11px] font-mono-tech text-[var(--ink-3)]">Pressure Drop ΔP</div>
              <div className="text-2xl font-mono-tech font-bold text-[var(--cyan)]">{cpRes.pressureDropKPa.toFixed(2)} kPa</div>
            </div>
            <div className="surface-card p-4">
              <div className="text-[11px] font-mono-tech text-[var(--ink-3)]">Thermal Resistance</div>
              <div className="text-2xl font-mono-tech font-bold text-[var(--ink)]">{(cpRes.rTotalKPerW * 1000).toFixed(1)} mK/W</div>
            </div>
            <div className="surface-card p-4">
              <div className="text-[11px] font-mono-tech text-[var(--ink-3)]">1st-Law Residual</div>
              <div className="text-xl font-mono-tech font-bold text-[var(--emerald)]">{cpRes.firstLawRelErr.toExponential(1)}</div>
            </div>
          </div>

          <div className="surface-card p-5">
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-serif-editorial text-lg font-semibold">Axial Wall &amp; Coolant Temperature Profile</h3>
              <span className="font-mono-tech text-xs text-[var(--emerald)]">
                Re = {cpRes.reynolds.toFixed(0)} · Nu = {cpRes.nusselt.toFixed(2)} · η_fin = {(cpRes.finEfficiency * 100).toFixed(1)}%
              </span>
            </div>
            <div className="h-[270px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <XAxis dataKey="x" stroke="#8c857a" fontSize={11} unit="mm" />
                  <YAxis stroke="#8c857a" fontSize={11} unit="°C" width={48} />
                  <Tooltip contentStyle={{ backgroundColor: '#161412', border: '1px solid rgba(235,181,104,0.34)', borderRadius: '10px', fontSize: '12px' }} />
                  <ReferenceLine y={85} stroke="#e87c7c" strokeDasharray="4 4" label={{ value: '85°C Limit', fill: '#e87c7c', fontSize: 10 }} />
                  <Line type="monotone" dataKey="tWall" stroke="#ebb568" strokeWidth={2.5} dot={false} name="Wall T_j (°C)" />
                  <Line type="monotone" dataKey="tFluid" stroke="#67c4f0" strokeWidth={2} dot={false} name="Bulk Coolant (°C)" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (solver.nativeKernel === 'hbm4-bifurcation') {
    const chartData = hbmRes.curveT.map((t, i) => ({
      t,
      gen: hbmRes.curveGen[i],
      diss: hbmRes.curveDiss[i],
    }));
    return (
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-4 surface-card p-5 space-y-4">
          <h2 className="font-serif-editorial text-xl font-semibold">3D-HBM4 Stack Parameters</h2>
          <Slider label="Dynamic Power Q_0" value={hbmQBase} min={10} max={140} step={2} unit="W" onChange={setHbmQBase} />
          <Slider label="Base Leakage Q_leak" value={hbmQLeak} min={1} max={15} step={0.5} unit="W" onChange={setHbmQLeak} />
          <Slider label="Stack R_th" value={hbmRth} min={0.25} max={1.5} step={0.05} unit="K/W" onChange={setHbmRth} />
          <Slider label="Coolant Temp" value={hbmTc} min={20} max={60} step={1} unit="°C" onChange={setHbmTc} />
        </div>
        <div className="lg:col-span-8 space-y-5">
          <div className={`surface-card p-4 flex items-center justify-between ${hbmRes.stable ? 'border-[var(--emerald)]/40' : 'border-[var(--rose)]/50'}`}>
            <div className="flex items-center gap-2.5">
              {hbmRes.stable ? <ShieldCheck className="h-5 w-5 text-[var(--emerald)]" /> : <AlertTriangle className="h-5 w-5 text-[var(--rose)]" />}
              <div>
                <div className="font-semibold text-sm">
                  {hbmRes.stable ? `Stable Equilibrium at ${hbmRes.tStableC?.toFixed(1)} °C` : 'THERMAL RUNAWAY — Fold Bifurcation Exceeded'}
                </div>
                <div className="font-mono-tech text-xs text-[var(--ink-3)]">
                  Q_crit = {hbmRes.qCriticalW.toFixed(1)} W · T_crit = {hbmRes.tCriticalC.toFixed(1)} °C · Margin = {hbmRes.marginW.toFixed(1)} W
                </div>
              </div>
            </div>
          </div>

          <div className="surface-card p-5">
            <h3 className="font-serif-editorial text-lg font-semibold mb-3">Heat Generation vs. Cooling Load Line (Saddle-Node Diagram)</h3>
            <div className="h-[270px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <XAxis dataKey="t" stroke="#8c857a" fontSize={11} unit="°C" />
                  <YAxis stroke="#8c857a" fontSize={11} unit="W" width={48} />
                  <Tooltip contentStyle={{ backgroundColor: '#161412', border: '1px solid rgba(235,181,104,0.34)', borderRadius: '10px', fontSize: '12px' }} />
                  <Line type="monotone" dataKey="gen" stroke="#e87c7c" strokeWidth={2.5} dot={false} name="Q_gen(T) [W]" />
                  <Line type="monotone" dataKey="diss" stroke="#54ba91" strokeWidth={2.2} dot={false} name="Q_diss(T) [W]" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (solver.nativeKernel === 'kerr-shadow') {
    return (
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-4 surface-card p-5 space-y-4">
          <h2 className="font-serif-editorial text-xl font-semibold">Kerr Metric Parameters</h2>
          <Slider label="Dimensionless Spin a*" value={kerrSpin} min={0.01} max={0.998} step={0.01} onChange={setKerrSpin} />
          <Slider label="Observer Inclination θ_0" value={kerrInc} min={10} max={90} step={1} unit="°" onChange={setKerrInc} />
          <div className="pt-3 border-t border-[var(--line)] space-y-1.5 font-mono-tech text-xs">
            <div className="flex justify-between"><span className="text-[var(--ink-3)]">r_ISCO (prograde)</span><span className="text-[var(--gold)]">{kerrRes.rIscoPrograde.toFixed(4)} M</span></div>
            <div className="flex justify-between"><span className="text-[var(--ink-3)]">Novikov-Thorne η</span><span className="text-[var(--emerald)]">{(kerrRes.radiativeEfficiency * 100).toFixed(2)}%</span></div>
            <div className="flex justify-between"><span className="text-[var(--ink-3)]">Shadow Width</span><span className="text-[var(--cyan)]">{kerrRes.shadowWidthM.toFixed(3)} M</span></div>
            <div className="flex justify-between"><span className="text-[var(--ink-3)]">D-Shape Shift</span><span className="text-[var(--violet)]">{kerrRes.centroidShiftM.toFixed(3)} M</span></div>
          </div>
        </div>
        <div className="lg:col-span-8 surface-card p-5">
          <h3 className="font-serif-editorial text-lg font-semibold mb-3">Bardeen Photon Ring &amp; Black Hole Shadow Contour (α, β)</h3>
          <div className="h-[320px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart>
                <XAxis type="number" dataKey="alpha" domain={[-7, 8]} stroke="#8c857a" fontSize={11} name="α (M)" />
                <YAxis type="number" dataKey="beta" domain={[-6, 6]} stroke="#8c857a" fontSize={11} name="β (M)" />
                <Tooltip contentStyle={{ backgroundColor: '#161412', border: '1px solid rgba(167,139,250,0.4)', borderRadius: '10px', fontSize: '12px' }} />
                <Scatter data={kerrRes.points} fill="#ebb568" line={{ stroke: '#ebb568', strokeWidth: 2 }} shape={() => <g />} />
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    );
  }

  if (solver.nativeKernel === 'cosmo-flrw') {
    return (
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-4 surface-card p-5 space-y-4">
          <h2 className="font-serif-editorial text-xl font-semibold">w0-wa FLRW Cosmology</h2>
          <Slider label="H_0" value={h0} min={64} max={76} step={0.2} unit="km/s/Mpc" onChange={setH0} />
          <Slider label="Ω_m" value={omegaM} min={0.2} max={0.45} step={0.005} onChange={setOmegaM} />
          <Slider label="w_0" value={w0} min={-1.3} max={-0.5} step={0.05} onChange={setW0} />
          <Slider label="w_a" value={wa} min={-1.5} max={0.8} step={0.1} onChange={setWa} />
          <div className="pt-3 border-t border-[var(--line)] space-y-1 font-mono-tech text-xs">
            <div className="flex justify-between"><span className="text-[var(--ink-3)]">Universe Age</span><span className="text-[var(--gold)]">{cosmoRes.ageGyr.toFixed(2)} Gyr</span></div>
            <div className="flex justify-between"><span className="text-[var(--ink-3)]">d_L(z=1)</span><span className="text-[var(--cyan)]">{cosmoRes.dlAtZ1Mpc.toFixed(0)} Mpc</span></div>
            <div className="flex justify-between"><span className="text-[var(--ink-3)]">μ(z=1)</span><span className="text-[var(--emerald)]">{cosmoRes.muAtZ1.toFixed(2)} mag</span></div>
          </div>
        </div>
        <div className="lg:col-span-8 surface-card p-5">
          <h3 className="font-serif-editorial text-lg font-semibold mb-3">Hubble Expansion Rate H(z) [km/s/Mpc]</h3>
          <div className="h-[290px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={cosmoRes.curve}>
                <XAxis dataKey="z" stroke="#8c857a" fontSize={11} />
                <YAxis stroke="#8c857a" fontSize={11} width={52} />
                <Tooltip contentStyle={{ backgroundColor: '#161412', border: '1px solid rgba(235,181,104,0.34)', borderRadius: '10px', fontSize: '12px' }} />
                <Line type="monotone" dataKey="hz" stroke="#a78bfa" strokeWidth={2.5} dot={false} name="H(z)" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    );
  }

  if (solver.nativeKernel === 'shock-tube-sod') {
    return (
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-4 surface-card p-5 space-y-4">
          <h2 className="font-serif-editorial text-xl font-semibold">Exact Riemann Sod Tube</h2>
          <Slider label="Time t" value={sodT} min={0.05} max={0.35} step={0.01} unit="s" onChange={setSodT} />
          <div className="pt-3 border-t border-[var(--line)] space-y-1 font-mono-tech text-xs">
            <div className="flex justify-between"><span className="text-[var(--ink-3)]">Star Pressure p*</span><span className="text-[var(--gold)]">{sodRes.pStar.toFixed(5)}</span></div>
            <div className="flex justify-between"><span className="text-[var(--ink-3)]">Contact Velocity u*</span><span className="text-[var(--cyan)]">{sodRes.uStar.toFixed(5)}</span></div>
            <div className="flex justify-between"><span className="text-[var(--ink-3)]">Shock Speed S</span><span className="text-[var(--emerald)]">{sodRes.shockSpeed.toFixed(5)}</span></div>
          </div>
        </div>
        <div className="lg:col-span-8 surface-card p-5">
          <h3 className="font-serif-editorial text-lg font-semibold mb-3">Exact Toro (2009) Density ρ(x), Velocity u(x) &amp; Pressure p(x)</h3>
          <div className="h-[290px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={sodRes.profile}>
                <XAxis dataKey="x" stroke="#8c857a" fontSize={11} />
                <YAxis stroke="#8c857a" fontSize={11} width={44} />
                <Tooltip contentStyle={{ backgroundColor: '#161412', border: '1px solid rgba(235,181,104,0.34)', borderRadius: '10px', fontSize: '12px' }} />
                <Line type="monotone" dataKey="rho" stroke="#ebb568" strokeWidth={2.5} dot={false} name="Density ρ" />
                <Line type="monotone" dataKey="u" stroke="#67c4f0" strokeWidth={2} dot={false} name="Velocity u" />
                <Line type="monotone" dataKey="p" stroke="#54ba91" strokeWidth={2} dot={false} name="Pressure p" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    );
  }

  if (solver.nativeKernel === 'rlvr-5gate') {
    return (
      <div className="space-y-5">
        <div className="flex flex-wrap gap-2">
          {(
            [
              ['honest', 'Verified Reference Solver'],
              ['hardcoded', 'Hardcoded Fixture Cheat'],
              ['soft-pinn', 'Unconstrained Soft-PINN'],
              ['unit-broken', 'Unit-Inconsistent Formula'],
            ] as const
          ).map(([id, lbl]) => (
            <button
              key={id}
              type="button"
              onClick={() => setRlvrStrat(id)}
              className={`rounded-xl px-4 py-2 font-mono-tech text-xs cursor-pointer ${
                rlvrStrat === id
                  ? 'bg-[var(--gold)] text-[#110f0d] font-semibold'
                  : 'border border-[var(--line)] bg-[var(--bg-card)] text-[var(--ink-2)]'
              }`}
            >
              {lbl}
            </button>
          ))}
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div className="surface-card p-5">
            <div className="font-mono-tech text-xs uppercase text-[var(--ink-3)]">Naive Point-Check Grader</div>
            <div className={`mt-1 text-xl font-mono-tech font-bold ${rlvrRes.naivePass ? 'text-[var(--gold)]' : 'text-[var(--rose)]'}`}>
              {rlvrRes.naivePass ? 'PASSED (Fooled on cheats!)' : 'REJECTED'}
            </div>
          </div>
          <div className="surface-card p-5">
            <div className="font-mono-tech text-xs uppercase text-[var(--ink-3)]">Periastra 5-Gate Physical IPT</div>
            <div className={`mt-1 text-xl font-mono-tech font-bold ${rlvrRes.rlvr5GatePass ? 'text-[var(--emerald)]' : 'text-[var(--rose)]'}`}>
              {rlvrRes.rlvr5GatePass ? 'CERTIFIED PASS ✓' : 'BLOCKED BY INVARIANCE GATE ✕'}
            </div>
          </div>
        </div>

        <div className="surface-card p-5 space-y-2.5">
          {rlvrRes.gates.map((g) => (
            <div key={g.name} className="flex items-center justify-between border-b border-[var(--line)] last:border-0 pb-2 text-xs font-mono-tech">
              <span className="text-[var(--ink)]">{g.name}</span>
              <span className={g.passed ? 'text-[var(--emerald)]' : 'text-[var(--rose)]'}>
                {g.passed ? 'PASS' : 'FAIL'} · {g.residual}
              </span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="surface-card p-6 space-y-4">
      <div className="font-mono-tech text-xs uppercase text-[var(--gold)]">Governing Equation</div>
      <div className="rounded-xl border border-[var(--line)] bg-[var(--bg)] p-4 font-mono-tech text-sm text-[var(--cyan)]">
        {solver.equation}
      </div>
      <p className="text-sm text-[var(--ink-2)] leading-relaxed">{solver.summary}</p>
      <div className="flex flex-wrap gap-3 pt-2">
        <a href="/workbench/coldplate-designer" className="btn-gold !text-xs">
          Try Live TS Cold-Plate Solver →
        </a>
        <a href="/workbench/kerr-shadow-raytracer" className="btn-ghost !text-xs">
          Try Live Kerr Shadow Raytracer
        </a>
        <a href="/workbench" className="btn-ghost !text-xs">
          Browse All 44 Solvers
        </a>
      </div>
    </div>
  );
}
