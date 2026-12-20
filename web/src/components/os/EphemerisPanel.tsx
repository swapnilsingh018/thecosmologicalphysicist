import { useMemo, useState, type SyntheticEvent } from 'react';
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Check, Plus, Trash2 } from 'lucide-react';
import { romeDateIso, TRACK_SPECS } from '../../lib/ephemerisSync';
import { useOsStore } from './useOsStore';

export default function EphemerisPanel() {
  const planner = useOsStore((s) => s.planner);
  const mutatePlanner = useOsStore((s) => s.mutatePlanner);

  const [deskTab, setDeskTab] = useState<'outputs' | 'priorities' | 'meetings'>('outputs');
  const [outHours, setOutHours] = useState('1.0');
  const [outCat, setOutCat] = useState('Principia');
  const [outText, setOutText] = useState('');
  const [priTitle, setPriTitle] = useState('');
  const [priDue, setPriDue] = useState('');
  const [mtgDate, setMtgDate] = useState(() => romeDateIso(0));
  const [mtgTime, setMtgTime] = useState('15:00');
  const [mtgTitle, setMtgTitle] = useState('');

  const todayIso = romeDateIso(0);
  const weekDates = useMemo(() => Array.from({ length: 7 }, (_, i) => romeDateIso(-6 + i)), []);

  const stats = useMemo(() => {
    const todayMap = planner.token_completions[todayIso] || {};
    const tracks = TRACK_SPECS.map((sp) => {
      const hrsToday = Math.max(0, Number(todayMap[sp.id] || 0));
      const wkHrs = weekDates.reduce(
        (acc, d) => acc + Math.max(0, Number(planner.token_completions[d]?.[sp.id] || 0)),
        0
      );
      return {
        ...sp,
        hrsToday,
        wkHrs,
        todayPct: Math.min(100, Math.round((hrsToday / sp.dailyTarget) * 100)),
        wkPct: Math.min(100, Math.round((wkHrs / sp.wkTarget) * 100)),
      };
    });

    const todayHrs = tracks.reduce((a, b) => a + b.hrsToday, 0);
    const weekHrs = tracks.reduce((a, b) => a + b.wkHrs, 0);
    const todayOuts = planner.productivity_log.filter((e) => e.date === todayIso).length;

    const chartData = weekDates.map((iso, idx) => {
      const dm = planner.token_completions[iso] || {};
      return {
        day: idx === 6 ? 'Today' : iso.slice(5),
        principia: Number(dm.principia || 0),
        horizon: Number(dm.horizon || 0),
        vanguard: Number(dm.vanguard || 0),
        night_desk: Number(dm.night_desk || 0),
      };
    });

    return { tracks, todayHrs, weekHrs, todayOuts, chartData };
  }, [planner, todayIso, weekDates]);

  const adjustHours = (trackId: string, delta: number) => {
    const nowMs = Date.now();
    mutatePlanner(
      (draft) => {
        const dayMap = { ...(draft.token_completions[todayIso] || {}) };
        const cur = Number(dayMap[trackId] || 0);
        dayMap[trackId] = Math.round(Math.max(0, Math.min(18, cur + delta)) * 10) / 10;
        draft.token_completions[todayIso] = dayMap;
        draft.track_updated_at[todayIso] = { ...(draft.track_updated_at[todayIso] || {}), [trackId]: nowMs };
        return draft;
      },
      { changed_day: todayIso, changed_track: trackId, changed_at: nowMs }
    );
  };

  const addOutput = (e: SyntheticEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!outText.trim()) return;
    const nowMs = Date.now();
    mutatePlanner((draft) => {
      draft.productivity_log.push({
        id: `p-${nowMs}`,
        date: todayIso,
        hours: Math.max(0.1, Number(outHours) || 1),
        output: outText.trim(),
        category: outCat,
        _updated_at: nowMs,
      });
      return draft;
    });
    setOutText('');
  };

  const addPriority = (e: SyntheticEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!priTitle.trim()) return;
    const nowMs = Date.now();
    mutatePlanner((draft) => {
      draft.priorities.push({
        id: `pr-${nowMs}`,
        title: priTitle.trim(),
        due: priDue,
        track: 'Principia',
        done: false,
        _updated_at: nowMs,
      });
      return draft;
    });
    setPriTitle('');
    setPriDue('');
  };

  const addMeeting = (e: SyntheticEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!mtgTitle.trim()) return;
    const nowMs = Date.now();
    mutatePlanner((draft) => {
      draft.meetings.push({
        id: `m-${nowMs}`,
        date: mtgDate,
        time: mtgTime,
        title: mtgTitle.trim(),
        done: false,
        _updated_at: nowMs,
      });
      return draft;
    });
    setMtgTitle('');
  };

  return (
    <div className="space-y-6">
      {/* KPI Strip */}
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="surface-card p-5">
          <div className="font-mono-tech text-xs uppercase text-[var(--ink-3)]">Today ({todayIso})</div>
          <div className="mt-1 font-mono-tech text-3xl font-bold text-[var(--gold)]">{stats.todayHrs.toFixed(1)}h</div>
        </div>
        <div className="surface-card p-5">
          <div className="font-mono-tech text-xs uppercase text-[var(--ink-3)]">7-Day Rolling</div>
          <div className="mt-1 font-mono-tech text-3xl font-bold text-[var(--emerald)]">{stats.weekHrs.toFixed(1)}h</div>
        </div>
        <div className="surface-card p-5">
          <div className="font-mono-tech text-xs uppercase text-[var(--ink-3)]">Deliverables Today</div>
          <div className="mt-1 font-mono-tech text-3xl font-bold text-[var(--cyan)]">{stats.todayOuts}</div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Focus Track Steppers */}
        <section className="lg:col-span-7 surface-card p-5 space-y-4">
          <div className="flex items-center justify-between border-b border-[var(--line)] pb-3">
            <h2 className="font-serif-editorial text-xl font-semibold">Focus Tracks · Instant Cross-Device Sync</h2>
            <span className="font-mono-tech text-[11px] text-[var(--ink-3)]">Auto-renews 00:00 CET</span>
          </div>

          <div className="space-y-3">
            {stats.tracks.map((tr) => (
              <div
                key={tr.id}
                className="rounded-xl border border-[var(--line)] bg-[var(--bg-elev)] p-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
              >
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <span className="h-2.5 w-2.5 rounded-full shrink-0" style={{ backgroundColor: tr.color }} />
                    <span className="font-semibold text-sm text-[var(--ink)]">{tr.name}</span>
                    <span className="font-mono-tech text-xs text-[var(--ink-3)]">
                      7d: {tr.wkHrs.toFixed(1)}h / {tr.wkTarget}h
                    </span>
                  </div>
                  <div className="mt-2 h-1.5 w-full rounded-full bg-[var(--bg)] overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-300"
                      style={{ width: `${tr.todayPct}%`, backgroundColor: tr.color }}
                    />
                  </div>
                </div>

                <div className="flex items-center justify-between sm:justify-end gap-3">
                  <div className="font-mono-tech text-sm font-semibold text-[var(--ink)] min-w-[74px] text-right">
                    {tr.hrsToday.toFixed(1)}h <span className="text-[var(--ink-3)] font-normal">/ {tr.dailyTarget}h</span>
                  </div>
                  <div className="flex items-center gap-1">
                    {[0.5, 1, 1.5].map((d) => (
                      <button
                        key={d}
                        type="button"
                        onClick={() => adjustHours(tr.id, d)}
                        className="rounded-md border border-[var(--line)] bg-[var(--bg-card)] px-2 py-1 font-mono-tech text-xs text-[var(--ink)] hover:border-[var(--line-strong)] hover:text-[var(--gold)] active:scale-95 transition cursor-pointer"
                      >
                        +{d}
                      </button>
                    ))}
                    <button
                      type="button"
                      onClick={() => adjustHours(tr.id, -0.5)}
                      aria-label={`Undo 0.5 hours on ${tr.name}`}
                      className="rounded-md border border-[var(--line)] px-2 py-1 font-mono-tech text-xs text-[var(--ink-3)] hover:text-[var(--rose)] cursor-pointer"
                    >
                      −0.5
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* 7-Day Recharts Visualization */}
        <section className="lg:col-span-5 surface-card p-5 flex flex-col justify-between">
          <div className="border-b border-[var(--line)] pb-3 mb-4">
            <h2 className="font-serif-editorial text-xl font-semibold">7-Day Focus Cadence</h2>
            <p className="text-xs text-[var(--ink-3)]">Stacked hours across all 4 tracks</p>
          </div>
          <div className="h-[240px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stats.chartData}>
                <XAxis dataKey="day" stroke="#8c857a" fontSize={11} tickLine={false} axisLine={false} />
                <YAxis stroke="#8c857a" fontSize={11} tickLine={false} axisLine={false} width={28} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#161412',
                    border: '1px solid rgba(235,181,104,0.34)',
                    borderRadius: '10px',
                    fontSize: '12px',
                  }}
                />
                <Bar dataKey="principia" stackId="a" fill="#ebb568" name="Principia" radius={[0, 0, 0, 0]} />
                <Bar dataKey="horizon" stackId="a" fill="#a78bfa" name="Horizon" />
                <Bar dataKey="vanguard" stackId="a" fill="#67c4f0" name="Vanguard" />
                <Bar dataKey="night_desk" stackId="a" fill="#54ba91" name="Night Desk" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>

      {/* Outputs / Priorities / Meetings Desk */}
      <section className="surface-card p-5 space-y-4">
        <div className="flex flex-wrap items-center gap-2 border-b border-[var(--line)] pb-3">
          {(
            [
              ['outputs', `Deliverables (${planner.productivity_log.filter((e) => e.date === todayIso).length})`],
              ['priorities', `Priorities (${planner.priorities.filter((p) => !p.done).length})`],
              ['meetings', `Meetings (${planner.meetings.filter((m) => !m.done).length})`],
            ] as const
          ).map(([id, lbl]) => (
            <button
              key={id}
              type="button"
              onClick={() => setDeskTab(id)}
              className={`rounded-lg px-3 py-1.5 font-mono-tech text-xs cursor-pointer ${
                deskTab === id
                  ? 'bg-[var(--gold)] text-[#110f0d] font-semibold'
                  : 'border border-[var(--line)] text-[var(--ink-2)] hover:border-[var(--line-strong)]'
              }`}
            >
              {lbl}
            </button>
          ))}
        </div>

        {deskTab === 'outputs' && (
          <div className="space-y-4">
            <form onSubmit={addOutput} className="flex flex-wrap gap-2">
              <input
                type="number"
                step="0.5"
                min="0.5"
                max="16"
                value={outHours}
                onChange={(e) => setOutHours(e.target.value)}
                className="w-20 rounded-lg border border-[var(--line)] bg-[var(--bg)] px-2.5 py-2 text-xs font-mono-tech"
              />
              <select
                value={outCat}
                onChange={(e) => setOutCat(e.target.value)}
                className="rounded-lg border border-[var(--line)] bg-[var(--bg)] px-2.5 py-2 text-xs font-mono-tech"
              >
                <option value="Principia">Principia</option>
                <option value="Horizon">Horizon</option>
                <option value="Vanguard">Vanguard</option>
                <option value="Night Desk">Night Desk</option>
              </select>
              <input
                type="text"
                value={outText}
                onChange={(e) => setOutText(e.target.value)}
                placeholder="Concrete deliverable shipped..."
                className="flex-1 min-w-[200px] rounded-lg border border-[var(--line)] bg-[var(--bg)] px-3 py-2 text-xs"
                required
              />
              <button type="submit" className="btn-gold !py-2 !px-3.5 !text-xs">
                <Plus className="h-3.5 w-3.5" /> Log
              </button>
            </form>
            <div className="space-y-2">
              {planner.productivity_log.slice(-8).reverse().map((e) => (
                <div key={e.id} className="flex items-center justify-between rounded-lg border border-[var(--line)] px-3.5 py-2 text-xs">
                  <span>
                    <strong className="font-mono-tech text-[var(--gold)]">{e.date}</strong> · {e.hours}h ({e.category}) — {e.output}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {deskTab === 'priorities' && (
          <div className="space-y-4">
            <form onSubmit={addPriority} className="flex flex-wrap gap-2">
              <input
                type="text"
                value={priTitle}
                onChange={(e) => setPriTitle(e.target.value)}
                placeholder="Add exam or active priority..."
                className="flex-1 min-w-[200px] rounded-lg border border-[var(--line)] bg-[var(--bg)] px-3 py-2 text-xs"
                required
              />
              <input
                type="date"
                value={priDue}
                onChange={(e) => setPriDue(e.target.value)}
                className="rounded-lg border border-[var(--line)] bg-[var(--bg)] px-2.5 py-2 text-xs font-mono-tech"
              />
              <button type="submit" className="btn-gold !py-2 !px-3.5 !text-xs">Add</button>
            </form>
            <div className="space-y-2">
              {planner.priorities.map((p) => (
                <div key={p.id} className="flex items-center justify-between gap-2 rounded-lg border border-[var(--line)] px-3.5 py-2 text-xs">
                  <button
                    type="button"
                    onClick={() =>
                      mutatePlanner((draft) => {
                        const item = draft.priorities.find((x) => x.id === p.id);
                        if (item) {
                          item.done = !item.done;
                          item.completed_on = item.done ? todayIso : '';
                          item._updated_at = Date.now();
                        }
                        return draft;
                      })
                    }
                    className="flex items-center gap-2 text-left cursor-pointer"
                  >
                    <span className={`flex h-4 w-4 items-center justify-center rounded border ${p.done ? 'bg-[var(--emerald)] border-[var(--emerald)] text-black' : 'border-[var(--line)]'}`}>
                      {p.done && <Check className="h-3 w-3" />}
                    </span>
                    <span className={p.done ? 'line-through text-[var(--ink-3)]' : 'text-[var(--ink)]'}>
                      {p.title} {p.due ? `(${p.due})` : ''}
                    </span>
                  </button>
                  <button
                    type="button"
                    aria-label="Delete priority"
                    onClick={() =>
                      mutatePlanner(
                        (draft) => {
                          draft.priorities = draft.priorities.filter((x) => x.id !== p.id);
                          draft.deleted_ids = [...draft.deleted_ids, p.id].slice(-150);
                          return draft;
                        },
                        { deleted_ids: [p.id] }
                      )
                    }
                    className="text-[var(--ink-3)] hover:text-[var(--rose)] cursor-pointer"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {deskTab === 'meetings' && (
          <div className="space-y-4">
            <form onSubmit={addMeeting} className="flex flex-wrap gap-2">
              <input type="date" value={mtgDate} onChange={(e) => setMtgDate(e.target.value)} className="rounded-lg border border-[var(--line)] bg-[var(--bg)] px-2.5 py-2 text-xs font-mono-tech" required />
              <input type="text" value={mtgTime} onChange={(e) => setMtgTime(e.target.value)} placeholder="15:00" className="w-24 rounded-lg border border-[var(--line)] bg-[var(--bg)] px-2.5 py-2 text-xs font-mono-tech" required />
              <input type="text" value={mtgTitle} onChange={(e) => setMtgTitle(e.target.value)} placeholder="Meeting title..." className="flex-1 min-w-[200px] rounded-lg border border-[var(--line)] bg-[var(--bg)] px-3 py-2 text-xs" required />
              <button type="submit" className="btn-gold !py-2 !px-3.5 !text-xs">Add</button>
            </form>
            <div className="space-y-2">
              {planner.meetings.map((m) => (
                <div key={m.id} className="flex items-center justify-between gap-2 rounded-lg border border-[var(--line)] px-3.5 py-2 text-xs">
                  <span className={m.done ? 'line-through text-[var(--ink-3)]' : ''}>
                    <strong className="font-mono-tech text-[var(--gold)]">{m.date} {m.time}</strong> — {m.title}
                  </span>
                  <button
                    type="button"
                    aria-label="Delete meeting"
                    onClick={() =>
                      mutatePlanner(
                        (draft) => {
                          draft.meetings = draft.meetings.filter((x) => x.id !== m.id);
                          draft.deleted_ids = [...draft.deleted_ids, m.id].slice(-150);
                          return draft;
                        },
                        { deleted_ids: [m.id] }
                      )
                    }
                    className="text-[var(--ink-3)] hover:text-[var(--rose)] cursor-pointer"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
