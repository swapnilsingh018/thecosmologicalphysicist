import { Area, AreaChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { useOsStore } from './useOsStore';

export default function AurumFinancePanel() {
  const vault = useOsStore((s) => s.vault);
  const fin = vault?.finance;
  const projects = fin?.projects || [];
  const monthly = fin?.monthly_projection || [];
  const fiveYr = fin?.five_year_projection || [];

  const totalEarned = Number(fin?.summary?.total_earned_usd ?? 0);
  const pendingUsd = Number(fin?.summary?.pending_pipeline_usd ?? 0);
  const annualProj = Number(fin?.summary?.annual_projected_usd ?? 0);

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="surface-card p-5">
          <div className="font-mono-tech text-xs uppercase text-[var(--ink-3)]">Realized Earnings</div>
          <div className="mt-1 font-mono-tech text-3xl font-bold text-[var(--emerald)]">
            ${totalEarned.toLocaleString()}
          </div>
        </div>
        <div className="surface-card p-5">
          <div className="font-mono-tech text-xs uppercase text-[var(--ink-3)]">Active Milestones / Pipeline</div>
          <div className="mt-1 font-mono-tech text-3xl font-bold text-[var(--gold)]">
            ${pendingUsd.toLocaleString()}
          </div>
        </div>
        <div className="surface-card p-5">
          <div className="font-mono-tech text-xs uppercase text-[var(--ink-3)]">Annualized Run-Rate</div>
          <div className="mt-1 font-mono-tech text-3xl font-bold text-[var(--cyan)]">
            ${annualProj.toLocaleString()}
          </div>
        </div>
      </div>

      {monthly.length > 0 && (
        <section className="surface-card p-5 space-y-3">
          <h2 className="font-serif-editorial text-xl font-semibold">12-Month Net Cash-Flow Trajectory</h2>
          <div className="h-[240px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={monthly}>
                <XAxis dataKey="month" stroke="#8c857a" fontSize={11} />
                <YAxis stroke="#8c857a" fontSize={11} width={48} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#161412',
                    border: '1px solid rgba(235,181,104,0.34)',
                    borderRadius: '10px',
                    fontSize: '12px',
                  }}
                />
                <Area type="monotone" dataKey="expected_usd" stroke="#ebb568" fill="#ebb568" fillOpacity={0.18} name="Expected ($)" />
                <Area type="monotone" dataKey="base_usd" stroke="#54ba91" fill="#54ba91" fillOpacity={0.14} name="Base ($)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>
      )}

      {fiveYr.length > 0 && (
        <section className="surface-card p-5 space-y-3">
          <h2 className="font-serif-editorial text-xl font-semibold">5-Year Wealth &amp; Advisory Scaling Model</h2>
          <div className="h-[220px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={fiveYr}>
                <XAxis dataKey="year" stroke="#8c857a" fontSize={11} />
                <YAxis stroke="#8c857a" fontSize={11} width={54} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#161412',
                    border: '1px solid rgba(84,186,145,0.35)',
                    borderRadius: '10px',
                    fontSize: '12px',
                  }}
                />
                <Area type="monotone" dataKey="upside_usd" stroke="#67c4f0" fill="#67c4f0" fillOpacity={0.12} name="Upside ($)" />
                <Area type="monotone" dataKey="base_usd" stroke="#54ba91" fill="#54ba91" fillOpacity={0.2} name="Base ($)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </section>
      )}

      <section className="surface-card p-5 space-y-3">
        <h2 className="font-serif-editorial text-xl font-semibold">Active Contracts &amp; Mandates</h2>
        {projects.length === 0 ? (
          <p className="text-xs text-[var(--ink-3)]">No contract milestones loaded in vault snapshot.</p>
        ) : (
          <div className="grid gap-3 md:grid-cols-2">
            {projects.map((p, idx) => (
              <div key={idx} className="rounded-xl border border-[var(--line)] p-4 flex items-center justify-between gap-3">
                <div>
                  <div className="font-semibold text-sm text-[var(--ink)]">{p.name}</div>
                  <div className="font-mono-tech text-xs text-[var(--ink-3)]">{p.client ?? ''} · {p.status ?? 'Active'}</div>
                </div>
                <div className="text-right font-mono-tech text-xs">
                  <div className="text-[var(--gold)] font-semibold">${Number(p.value_usd || 0).toLocaleString()}</div>
                  <div className="text-[var(--emerald)]">Paid ${Number(p.paid_usd || 0).toLocaleString()}</div>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
