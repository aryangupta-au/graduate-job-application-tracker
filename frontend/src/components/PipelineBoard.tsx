import type { Application, Job, Stage } from "../types";
const COLUMNS: Stage[] = ["saved", "applied", "screening", "interview", "offer", "rejected"];
export function PipelineBoard({ applications, jobs }: { applications: Application[]; jobs: Job[] }) {
  const byId = new Map(jobs.map((j) => [j.id, j]));
  return (<section aria-label="Application pipeline"><h2>Pipeline</h2>
    <div className="board">{COLUMNS.map((stage) => (
      <div className="column" key={stage}><h3>{stage}</h3>
        {applications.filter((a) => a.stage === stage).map((a) => (
          <article className="card" key={a.id}>
            <strong>{byId.get(a.job_id)?.company ?? "Unknown company"}</strong>
            <span>{byId.get(a.job_id)?.title}</span>
            {a.deadline && <small>Deadline {a.deadline}</small>}
            {a.resume_version && <small>Resume: {a.resume_version}</small>}
          </article>))}
      </div>))}</div></section>);
}
