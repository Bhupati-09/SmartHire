export interface PredictionProbabilities {
  poor_match: number;
  potential_match: number;
  good_match: number;
}

export interface RequirementResult {
  requirement: string;
  type: string;
  importance: string;
  status: string;
}

export interface AnalysisResult {
  model_name: string;
  score: number;
  suitability: string;
  predicted_label: number;
  top_class_probability: number;
  probabilities: PredictionProbabilities;
  matched_skills: string[];
  mentioned_skills: string[];
  missing_mandatory: string[];
  contradicted: string[];
  experience_years: number | null;
  experience_assessment: string;
  degree_level: number | null;
  degree_assessment: string;
  requirements: RequirementResult[];
}

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, init);
  } catch {
    throw new Error(`Cannot reach the SmartHire backend at ${API_BASE_URL}. Start the Python API and retry.`);
  }

  if (!response.ok) {
    const body: unknown = await response.json().catch(() => null);
    const detail =
      typeof body === "object" &&
      body !== null &&
      "detail" in body &&
      typeof body.detail === "string"
        ? body.detail
        : `The backend returned HTTP ${response.status}.`;
    throw new Error(detail);
  }

  return (await response.json()) as T;
}

export function getApiBaseUrl(): string {
  return API_BASE_URL;
}

export function checkBackendHealth(signal?: AbortSignal): Promise<{ status: string; service: string }> {
  return request("/health", { signal });
}

export function analyzeText(resumeText: string, jobDescription: string): Promise<AnalysisResult> {
  return request("/analyze-text", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ resume_text: resumeText, job_description: jobDescription }),
  });
}

export function analyzeFiles(resume: File, jobDescription: File): Promise<AnalysisResult> {
  const formData = new FormData();
  formData.append("resume", resume);
  formData.append("job_description", jobDescription);
  return request("/analyze", { method: "POST", body: formData });
}
