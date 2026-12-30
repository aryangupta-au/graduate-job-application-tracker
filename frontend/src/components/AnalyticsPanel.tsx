import type { Analytics } from "../types";
export function AnalyticsPanel({ analytics }: { analytics: Analytics | null }) {
  if (!analytics) return <section><h2>Analytics</h2><p>Loading…</p></section>;
  const reached = analytics.funnel.reached;
  const max = Math.max(1, ...Object.values(reached));
  return (<section aria-label="Funnel analytics"><h2>Funnel (stage reached)</h2>
    {Object.entries(reached).map(([stage, count]) => (
      <div className="bar-row" key={stage}><span>{stage}</span>
        <div className="bar" style={{ width: `${(count / max) * 100}%` }} />
        <strong>{count}</strong></div>))}
    <p className="note">From applications recorded in this tracker only.</p></section>);
}
