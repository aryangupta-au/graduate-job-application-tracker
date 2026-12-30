import type { SkillGapRow } from "../types";
export function SkillGapPanel({ coverage, missing }: { coverage: number; missing: SkillGapRow[] }) {
  return (<section aria-label="Skill gap"><h2>Skill gap</h2>
    <p>Profile covers {coverage}% of distinct skills requested.</p>
    <ol>{missing.slice(0, 8).map((row) => (
      <li key={row.skill}>{row.skill} — {row.advertisements} ads ({row.share_of_ads_percent}%)</li>))}
    </ol><p className="note">Keyword matching with a curated dictionary; simplified.</p></section>);
}
