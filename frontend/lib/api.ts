const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("access_token");
}

async function send(path: string, options: RequestInit = {}): Promise<Response> {
  const token = getToken();
  const headers = new Headers(options.headers);

  if (!(options.body instanceof FormData) && options.body) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = await response.json();
      if (typeof body.detail === "string") {
        detail = body.detail;
      } else if (Array.isArray(body.detail)) {
        detail = body.detail
          .map((d: { msg?: string }) => d.msg)
          .filter(Boolean)
          .join("; ");
      }
    } catch {
      // no JSON body
    }
    throw new ApiError(detail, response.status);
  }

  return response;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await send(path, options);
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}

// ---- Core Types ----

export type UserRole = "student" | "company" | "college" | "admin";
export type ApprovalStatus = "approved" | "pending" | "rejected";

export type User = {
  id: number;
  full_name: string;
  email: string;
  role: UserRole;
  approval_status: ApprovalStatus;
  is_active: boolean;
  organization_id?: number | null;
  organization_name?: string | null;
  cohort_id?: number | null;
  created_at?: string | null;
};

export type Organization = {
  id: number;
  name: string;
  type: "company" | "college" | string;
  domain: string | null;
  is_verified: boolean;
  member_count: number;
  created_at?: string | null;
  updated_at?: string | null;
};

export type AdminStatistics = {
  total_organizations: number;
  total_companies: number;
  total_colleges: number;
  verified_organizations: number;
  pending_approvals: number;
  total_users: number;
  total_students: number;
  total_company_users: number;
  total_college_users: number;
  total_admins: number;
  total_jobs: number;
  total_resumes: number;
};

export type CollegeProfile = {
  has_organization: boolean;
  organization_id: number | null;
  college_name: string | null;
  domain: string | null;
  is_verified: boolean;
  department_count: number;
  cohort_count: number;
  student_count: number;
};

export type CollegeCohort = {
  id: number;
  organization_id: number;
  name: string;
  department: string | null;
  graduation_year: number | null;
  student_count: number;
  is_active: boolean;
  created_at?: string | null;
};

export type CollegeDepartment = {
  id: number;
  organization_id: number;
  name: string;
  code: string | null;
  description: string | null;
  student_count: number;
  created_at?: string | null;
};

export type CollegeStudent = {
  id: number;
  full_name: string;
  email: string;
  approval_status: ApprovalStatus | string;
  cohort_id: number | null;
  skills: string[];
};

export type CompanyProfile = {
  has_organization: boolean;
  organization_id: number | null;
  company_name: string | null;
  domain: string | null;
  is_verified: boolean;
  job_count: number;
  open_job_count: number;
};

export type Job = {
  id: number;
  title: string;
  description: string;
  company: string;
  location: string | null;
  experience_required: string | null;
  required_skills: string | null;
  created_by?: number | null;
  organization_id?: number | null;
  status?: "open" | "closed" | string;
  visibility?: "public" | "college_exclusive" | string;
  created_at?: string | null;
};

export type JobCreateInput = {
  title: string;
  description: string;
  company: string;
  location?: string;
  experience_required?: string;
  required_skills?: string;
  status?: "open" | "closed";
  visibility?: "public" | "college_exclusive";
};

export type JobUpdateInput = Partial<JobCreateInput>;

export type Resume = {
  id: number;
  original_filename: string;
  file_type: string;
  status: string;
  created_at: string;
};

export type ResumeAnalysis = {
  name: string | null;
  skills: string[];
};

export type JobMatch = {
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
};

export type CareerAnalysis = {
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
  skill_gap_count: number;
  recommendations: { skill: string; priority: string }[];
};

export type StudentProfileSummary = {
  id: number;
  full_name: string;
  email: string;
  role: UserRole | string;
  approval_status: ApprovalStatus | string;
  organization_name: string | null;
  cohort_name: string | null;
  resume_count: number;
  last_resume_processed: string | null;
  skills: string[];
};

export type StudentSkillsResponse = {
  skills: string[];
  categories: Record<string, string[]>;
  proficiency: Record<string, string>;
  resume_count: number;
};

export type StudentJobMatch = {
  job_id: number;
  title: string;
  company: string;
  location: string | null;
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
};

export type StudentSkillGap = {
  matched: string[];
  missing: string[];
  gap_count: number;
  match_score: number;
  recommendations: string[];
  jobs_analyzed: number;
};

// ---- Auth & User Profile ----

export function registerUser(data: {
  full_name: string;
  email: string;
  password: string;
  role?: "student" | "company" | "college";
}) {
  return request<User>("/api/v1/auth/register", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function login(email: string, password: string) {
  return request<{ access_token: string; token_type: string }>(
    "/api/v1/auth/login",
    {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }
  );
}

export function getMe() {
  return request<User>("/api/v1/users/me");
}

export function updateProfile(data: { full_name?: string; email?: string }) {
  return request<User>("/api/v1/users/me", {
    method: "PUT",
    body: JSON.stringify(data),
  });
}

export function deactivateAccount() {
  return request<{ message: string }>("/api/v1/users/me", {
    method: "DELETE",
  });
}

// ---- Admin APIs ----

export function getPendingApprovals() {
  return request<User[]>("/api/v1/admin/users/pending");
}

export function approvePendingUser(userId: number) {
  return request<User>(`/api/v1/admin/users/${userId}/approve`, {
    method: "POST",
  });
}

export function rejectPendingUser(userId: number) {
  return request<User>(`/api/v1/admin/users/${userId}/reject`, {
    method: "POST",
  });
}

export function getAdminStatistics() {
  return request<AdminStatistics>("/api/v1/admin/statistics");
}

export function getAllOrganizations(skip = 0, limit = 50) {
  return request<Organization[]>(
    `/api/v1/admin/organizations?skip=${skip}&limit=${limit}`
  );
}

export function verifyOrganization(orgId: number) {
  return request<Organization>(`/api/v1/admin/organizations/${orgId}/verify`, {
    method: "POST",
  });
}

export function getAllUsers(skip = 0, limit = 50) {
  return request<User[]>(`/api/v1/admin/users?skip=${skip}&limit=${limit}`);
}

// ---- College APIs ----

export function getCollegeProfile() {
  return request<CollegeProfile>("/api/v1/college/profile");
}

export function getCollegeCohorts() {
  return request<CollegeCohort[]>("/api/v1/college/cohorts");
}

export function getCollegeCohortsDetail() {
  return getCollegeCohorts();
}

export function createCollegeCohort(data: {
  name: string;
  department?: string;
  graduation_year?: number;
}) {
  return request<CollegeCohort>("/api/v1/college/cohorts", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function getCollegeStudents() {
  return request<CollegeStudent[]>("/api/v1/college/students");
}

export function getCollegeDepartments() {
  return request<CollegeDepartment[]>("/api/v1/college/departments");
}

export function createCollegeDepartment(data: {
  name: string;
  code?: string;
  description?: string;
}) {
  return request<CollegeDepartment>("/api/v1/college/departments", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

// ---- Company & Organization APIs ----

export function getCompanyProfile() {
  return request<CompanyProfile>("/api/v1/company/profile");
}

export function getCompanyJobs() {
  return request<Job[]>("/api/v1/company/jobs");
}

export function getUserOrganizations() {
  return request<Organization[]>("/api/v1/organizations/");
}

// ---- Jobs ----

export function getJobs() {
  return request<Job[]>("/api/v1/jobs/");
}

export function getJob(jobId: number) {
  return request<Job>(`/api/v1/jobs/${jobId}`);
}

export function createJob(data: JobCreateInput) {
  return request<Job>("/api/v1/jobs/", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function updateJob(jobId: number, data: JobUpdateInput) {
  return request<Job>(`/api/v1/jobs/${jobId}`, {
    method: "PUT",
    body: JSON.stringify(data),
  });
}

export function deleteJob(jobId: number) {
  return request<void>(`/api/v1/jobs/${jobId}`, {
    method: "DELETE",
  });
}

export function getJobSkills(jobId: number) {
  return request<string[]>(`/api/v1/jobs/${jobId}/skills`);
}

export function matchJob(jobId: number, resumeId: number) {
  return request<JobMatch>(`/api/v1/jobs/${jobId}/match/${resumeId}`, {
    method: "POST",
  });
}

export function getCareerAnalysis(jobId: number, resumeId: number) {
  return request<CareerAnalysis>(
    `/api/v1/jobs/${jobId}/career-analysis/${resumeId}`,
    { method: "POST" }
  );
}

export function getAiAdvice(jobId: number, resumeId: number) {
  return request<{ advice: string }>(
    `/api/v1/jobs/${jobId}/ai-advice/${resumeId}`,
    { method: "POST" }
  );
}

export function askAssistant(
  jobId: number,
  resumeId: number,
  question: string
) {
  return request<{ answer: string }>(
    `/api/v1/jobs/${jobId}/assistant/${resumeId}`,
    {
      method: "POST",
      body: JSON.stringify({ question }),
    }
  );
}

// ---- Student Portal APIs ----

export function getStudentProfile() {
  return request<StudentProfileSummary>("/api/v1/students/me/profile");
}

export function getStudentSkills() {
  return request<StudentSkillsResponse>("/api/v1/students/me/skills");
}

export function getMyJobMatches() {
  return request<StudentJobMatch[]>("/api/v1/students/me/job-matches");
}

export function analyzeSkillGap() {
  return request<StudentSkillGap>("/api/v1/students/me/skill-gap");
}

// ---- Market intelligence ----

export type MarketEvidence = {
  title: string;
  company: string;
  location: string | null;
  link: string | null;
  gaps_in_posting: number;
};

export type MarketRecommendation = {
  skill: string;
  jobs_unlocked: number;
  estimated_weeks: number;
  jobs_per_week: number;
  trend_direction: "rising" | "stable" | "falling" | "unknown";
  trend_momentum: number | null;
  score: number;
  evidence: MarketEvidence[];
};

export type MarketAgentStep = {
  step: string;
  detail: string;
  ms: number;
};

export type MarketScan = {
  role: string;
  location: string;
  postings_scanned: number;
  postings_analyzed: number;
  your_skills: string[];
  already_qualified: number;
  near_matches: number;
  recommendations: MarketRecommendation[];
  agent_trace: MarketAgentStep[];
  serpapi_live_calls: number;
  serpapi_cache_hits: number;
};

export function runMarketScan(data: {
  role: string;
  location: string;
  resume_id: number;
}) {
  return request<MarketScan>("/api/v1/market/scan", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

// ---- CV builder ----

export type CVExperience = {
  role: string | null;
  company: string | null;
  location: string | null;
  start: string | null;
  end: string | null;
  bullets: string[];
};

export type TailoredCV = {
  full_name: string;
  headline: string;
  email: string | null;
  phone: string | null;
  location: string | null;
  links: string[];
  summary: string;
  skills: string[];
  experience: CVExperience[];
  projects: { name: string; bullets: string[] }[];
  education: {
    degree: string | null;
    institution: string | null;
    year: string | null;
    details: string | null;
  }[];
  certifications: string[];
};

export type ATSReport = {
  keywords: string[];
  matched_before: string[];
  matched_after: string[];
  missing: string[];
  coverage_before: number;
  coverage_after: number;
};

export type CVTailorResult = {
  cv: TailoredCV;
  ats: ATSReport;
  removed_skills: string[];
  warnings: string[];
};

export type JobPosting = {
  title: string;
  company: string;
  location: string | null;
  description: string;
  link: string | null;
};

export function tailorCV(data: {
  resume_id: number;
  job_title: string;
  company: string;
  job_description: string;
}) {
  return request<CVTailorResult>("/api/v1/cv/tailor", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function searchJobPostings(q: string, location: string) {
  const params = new URLSearchParams({ q, location });
  return request<JobPosting[]>(`/api/v1/cv/job-search?${params.toString()}`);
}

export async function downloadCV(cv: TailoredCV, format: "pdf" | "docx") {
  const response = await send(`/api/v1/cv/render/${format}`, {
    method: "POST",
    body: JSON.stringify(cv),
  });
  const blob = await response.blob();
  const stem =
    (cv.full_name || "CV")
      .replace(/[^A-Za-z0-9]+/g, "_")
      .replace(/^_|_$/g, "") || "CV";
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `${stem}_CV.${format}`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

// ---- Resumes ----

export function getResumes() {
  return request<Resume[]>("/api/v1/resumes/");
}

export function uploadResume(file: File) {
  const formData = new FormData();
  formData.append("file", file);
  return request<Resume>("/api/v1/resumes/upload", {
    method: "POST",
    body: formData,
  });
}

export function deleteResume(resumeId: number) {
  return request<void>(`/api/v1/resumes/${resumeId}`, {
    method: "DELETE",
  });
}

export function analyzeResume(resumeId: number) {
  return request<ResumeAnalysis>(`/api/v1/resumes/${resumeId}/analysis`);
}
