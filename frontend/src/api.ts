export type RequestStatus = "queued" | "processing" | "done" | "failed";

export type SupportRequest = {
  id: string;
  title: string;
  description: string;
  status: RequestStatus;
  error_reason: string | null;
  created_at: string;
  updated_at: string;
};

type ListResponse = {
  items: SupportRequest[];
  page: number;
  page_size: number;
  total: number;
};

const API_URL = import.meta.env.VITE_API_URL ?? "";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), 10000);
  const response = await fetch(`${API_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    signal: controller.signal,
    ...options,
  }).finally(() => window.clearTimeout(timeout));
  if (!response.ok) throw new Error(`Ошибка API: ${response.status}`);
  return response.json() as Promise<T>;
}

export function listRequests(status?: RequestStatus | "all") {
  const query = status && status !== "all" ? `?status=${status}` : "";
  return request<ListResponse>(`/api/requests${query}`);
}

export function createRequest(title: string, description: string) {
  return request<SupportRequest>("/api/requests", {
    method: "POST",
    body: JSON.stringify({ title, description }),
  });
}
