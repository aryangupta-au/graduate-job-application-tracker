import { useEffect, useState } from "react";
import { fetchAnalytics, fetchApplications, fetchDeadlines, fetchJobs, fetchSkillGap } from "./api";
import { AnalyticsPanel } from "./components/AnalyticsPanel";
import { DeadlineCalendar } from "./components/DeadlineCalendar";
import { InterviewPrep } from "./components/InterviewPrep";
import { PipelineBoard } from "./components/PipelineBoard";
import { SkillGapPanel } from "./components/SkillGapPanel";
import type { Analytics, Application, Job, SkillGapRow } from "./types";

const PROFILE_SKILLS = ["Python", "TypeScript", "React", "Node.js", "SQL", "Docker", "Git", "Linux"];

export default function App() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [applications, setApplications] = useState<Application[]>([]);
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [coverage, setCoverage] = useState(0);
  const [missing, setMissing] = useState<SkillGapRow[]>([]);
  const [byDate, setByDate] = useState<Record<string, { application_id: number; company: string; title: string; days_remaining: number }[]>>({});
  const [error, setError] = useState("");
  useEffect(() => {
    Promise.all([fetchJobs(), fetchApplications(), fetchAnalytics(),
                 fetchSkillGap(PROFILE_SKILLS), fetchDeadlines()])
      .then(([j, a, an, gap, d]) => { setJobs(j.jobs); setApplications(a.applications);
        setAnalytics(an); setCoverage(gap.coverage_percent);
        setMissing(gap.missing_ranked_by_demand); setByDate(d.by_date); })
      .catch(() => setError("Could not reach the API. Start it with: jobtracker serve"));
  }, []);
  return (<main>
    <header><h1>Graduate Job Application Tracker</h1>
      <p>Australian graduate software, IT support, network and cybersecurity roles.</p>
      {error && <p role="alert" className="error">{error}</p>}</header>
    <PipelineBoard applications={applications} jobs={jobs} />
    <div className="grid"><AnalyticsPanel analytics={analytics} />
      <SkillGapPanel coverage={coverage} missing={missing} />
      <DeadlineCalendar byDate={byDate} /></div>
    <InterviewPrep />
  </main>);
}
