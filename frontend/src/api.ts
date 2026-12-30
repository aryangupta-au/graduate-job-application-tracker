import type { Analytics, Application, Job } from "./types";
const BASE = "/api";
async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${BASE}${path}`);
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  return (await response.json()) as T;
}
export const fetchJobs = () => getJson<{ jobs: Job[] }>("/jobs");
export const fetchApplications = () => getJson<{ applications: Application[] }>("/applications");
export const fetchAnalytics = () => getJson<Analytics>("/analytics");
export const fetchSkillGap = (skills: string[]) =>
  getJson<{ coverage_percent: number; missing_ranked_by_demand: { skill: string; advertisements: number; share_of_ads_percent: number }[] }>(
    `/skill-gap?skills=${encodeURIComponent(skills.join(","))}`);
export const fetchDeadlines = () =>
  getJson<{ by_date: Record<string, { application_id: number; company: string; title: string; days_remaining: number }[]> }>("/deadlines");
