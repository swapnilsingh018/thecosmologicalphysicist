import { describe, expect, it } from 'vitest';
import {
  evaluateRlvr5Gate,
  solveColdPlateCHT,
  solveCosmoFLRW,
  solveHbm4Bifurcation,
  solveKerrShadow,
  solveSodShockTube,
} from '../src/kernels/physicsKernels';

describe('Periastra Float64 TypeScript Physics Kernels', () => {
  it('closes Cold-Plate CHT First-Law energy balance to machine precision (< 1e-13)', () => {
    const r = solveColdPlateCHT({
      powerW: 1400,
      flowLpm: 2.2,
      tInletC: 32,
      channelWidthUm: 250,
      channelHeightUm: 1400,
      finWidthUm: 200,
      dieLengthMm: 45,
      dieWidthMm: 45,
    });
    expect(r.firstLawRelErr).toBeLessThan(1e-13);
    expect(r.tJunctionMaxC).toBeGreaterThan(r.tOutletC);
    expect(r.tOutletC).toBeGreaterThan(32);
    expect(r.pressureDropKPa).toBeGreaterThan(0);
    expect(r.finEfficiency).toBeGreaterThan(0.3);
    expect(r.finEfficiency).toBeLessThanOrEqual(1.0);
  });

  it('detects HBM4 saddle-node thermal bifurcation stability boundary accurately', () => {
    const safe = solveHbm4Bifurcation({ qBaseW: 40, qLeak0W: 4, tScaleK: 28, rThermalKPerW: 0.7, tCoolantC: 35 });
    expect(safe.stable).toBe(true);
    expect(safe.tStableC).not.toBeNull();
    expect(safe.tUnstableC).not.toBeNull();
    expect(safe.tStableC!).toBeLessThan(safe.tCriticalC);
    expect(safe.tUnstableC!).toBeGreaterThan(safe.tCriticalC);

    const runaway = solveHbm4Bifurcation({ qBaseW: 140, qLeak0W: 8, tScaleK: 28, rThermalKPerW: 1.2, tCoolantC: 45 });
    expect(runaway.stable).toBe(false);
    expect(runaway.marginW).toBeLessThan(0);
  });

  it('recovers exact Schwarzschild & extremal Kerr ISCO and Novikov-Thorne limits', () => {
    const schw = solveKerrShadow(0.0001, 85);
    expect(schw.rIscoPrograde).toBeCloseTo(6.0, 2);
    expect(schw.radiativeEfficiency).toBeCloseTo(1 - Math.sqrt(8 / 9), 3);
    expect(schw.shadowWidthM).toBeCloseTo(2 * Math.sqrt(27), 1);

    const highSpin = solveKerrShadow(0.998, 85);
    expect(highSpin.rIscoPrograde).toBeLessThan(1.3);
    expect(highSpin.radiativeEfficiency).toBeGreaterThan(0.3);
    expect(highSpin.centroidShiftM).toBeGreaterThan(1.0);
  });

  it('recovers Planck 2018 flat ΛCDM cosmic age (~13.8 Gyr)', () => {
    const res = solveCosmoFLRW({ h0: 67.4, omegaM: 0.315, w0: -1.0, wa: 0.0, zMax: 2.0 });
    expect(res.ageGyr).toBeGreaterThan(13.5);
    expect(res.ageGyr).toBeLessThan(14.1);
    expect(res.dlAtZ1Mpc).toBeGreaterThan(6000);
  });

  it('matches exact Toro (2009) Table 4.1 Sod Shock Tube star state to 4+ significant digits', () => {
    const sod = solveSodShockTube(0.25, 1.4);
    expect(sod.pStar).toBeCloseTo(0.30313, 4);
    expect(sod.uStar).toBeCloseTo(0.92745, 4);
    expect(sod.rhoStarL).toBeCloseTo(0.42632, 4);
    expect(sod.rhoStarR).toBeCloseTo(0.26557, 4);
  });

  it('blocks hardcoded cheats and soft-PINN leaks on RLVR 5-Gate IPT', () => {
    expect(evaluateRlvr5Gate('honest').rlvr5GatePass).toBe(true);
    const cheat = evaluateRlvr5Gate('hardcoded');
    expect(cheat.naivePass).toBe(true);
    expect(cheat.rlvr5GatePass).toBe(false);
    expect(evaluateRlvr5Gate('soft-pinn').rlvr5GatePass).toBe(false);
  });
});
