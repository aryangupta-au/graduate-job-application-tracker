export type Stage = "saved" | "applied" | "screening" | "interview" | "offer" | "rejected";
export interface Job { id: number; title: string; company: string; location: string;
  role_type: string; closing_date: string | null; synthetic: boolean; }
export interface Application { id: number; job_id: number; stage: Stage;
  applied_date: string | null; deadline: string | null; resume_version: string;
  next_stages: Stage[]; }
export interface SkillGapRow { skill: string; advertisements: number; share_of_ads_percent: number; }
export interface Analytics { funnel: { reached: Record<string, number>;
  conversion_percent: Record<string, number | null>; total_applications: number }; }
export interface DeadlineDay { application_id: number; company: string; title: string;
  stage: Stage; days_remaining: number; }
