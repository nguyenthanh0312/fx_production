import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ─── Types ───────────────────────────────────

export interface CrawlScript {
  name: string;
  filename: string;
  display_name: string;
  description: string;
  asset_type: string;
  icon: string;
}

export interface CrawlResult {
  status: 'success' | 'error';
  script_name: string;
  data_count: number;
  duration_seconds: number;
  message: string;
  data: any;
}

export interface CrawlAllResult {
  total_scripts: number;
  success_count: number;
  error_count: number;
  total_data_count: number;
  total_duration_seconds: number;
  results: CrawlResult[];
}

export interface ScheduleJob {
  job_id: string;
  name: string;
  script_name: string;
  type: 'interval' | 'cron';
  next_run_time: string;
  is_paused: boolean;
  interval_minutes?: number;
  interval_seconds?: number;
  day_of_week?: string;
  hour?: string;
  minute?: string;
}

export interface ScheduleRequest {
  script_name: string;
  schedule_type: 'interval' | 'cron';
  interval_minutes?: number;
  day_of_week?: string;
  hour?: number;
  minute?: number;
}

export interface CrawlLog {
  timestamp: string;
  script_name: string;
  status: 'success' | 'error';
  message: string;
  data_count: number;
  duration_seconds: number;
  trigger: 'manual' | 'scheduled';
  job_id: string | null;
}

export interface FailedJob {
  timestamp: string;
  script_name: string;
  error_type: string;
  error_message: string;
  traceback: string;
  trigger: 'manual' | 'scheduled';
  job_id: string | null;
}

// ─── API Functions ───────────────────────────

export const getCrawlScripts = async (): Promise<CrawlScript[]> => {
  const response = await apiClient.get<CrawlScript[]>('/crawl/scripts');
  return response.data;
};

export const runCrawlScript = async (scriptName: string): Promise<CrawlResult> => {
  const response = await apiClient.post<CrawlResult>(`/crawl/run/${scriptName}`);
  return response.data;
};

export const runAllCrawlScripts = async (): Promise<CrawlAllResult> => {
  const response = await apiClient.post<CrawlAllResult>('/crawl/run-all');
  return response.data;
};

export const getSchedules = async (): Promise<ScheduleJob[]> => {
  const response = await apiClient.get<ScheduleJob[]>('/crawl/schedules');
  return response.data;
};

export const createSchedule = async (config: ScheduleRequest): Promise<any> => {
  const response = await apiClient.post('/crawl/schedule', config);
  return response.data;
};

export const deleteSchedule = async (jobId: string): Promise<any> => {
  const response = await apiClient.delete(`/crawl/schedule/${jobId}`);
  return response.data;
};

export const pauseSchedule = async (jobId: string): Promise<any> => {
  const response = await apiClient.post(`/crawl/schedule/${jobId}/pause`);
  return response.data;
};

export const resumeSchedule = async (jobId: string): Promise<any> => {
  const response = await apiClient.post(`/crawl/schedule/${jobId}/resume`);
  return response.data;
};

export const getCrawlLogs = async (limit = 50, skip = 0): Promise<CrawlLog[]> => {
  const response = await apiClient.get<CrawlLog[]>('/crawl/logs', {
    params: { limit, skip },
  });
  return response.data;
};

export const getFailedJobs = async (limit = 50, skip = 0): Promise<FailedJob[]> => {
  const response = await apiClient.get<FailedJob[]>('/crawl/failed-jobs', {
    params: { limit, skip },
  });
  return response.data;
};
