export interface Site {
  id: number;
  clientName: string;
  address: string;
  latitude: number;
  longitude: number;
  roofAreaM2: number | null;
  peakKwp: number;
}
export type SiteInput = Omit<Site, "id">;
export interface Production { yearlyKwh: number; monthlyKwh: { month: number; kwh: number }[] }
export interface Scenario {selfUsedKwh: number;}
export interface BatteryResult {
  productionKwh: number;
  consumptionKwh: number;
  withoutBattery: Scenario;
  withBattery: Scenario;
  batteryAddsKwh: number;
}

export class ApiError extends Error {
  constructor(public status: number, message: string, public fields: Record<string, string> = {}) {
    super(message);
  }
}

let csrfToken = "";
export const setCsrf = (t: string) => { csrfToken = t; };

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (method !== "GET") headers["X-CSRF-Token"] = csrfToken;
  const res = await fetch(path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
  if (res.status === 204) return undefined as T;
  let data: any = null;
  try { data = await res.json(); } catch { /* non-JSON error */ }
  if (!res.ok) throw new ApiError(res.status, data?.error ?? `Request failed (${res.status})`, data?.errors ?? {});
  return data as T;
}

export const api = {
  me: () => request<{ email: string; csrfToken: string }>("GET", "/api/me"),
  login: (email: string, password: string) =>
    request<{ email: string; csrfToken: string }>("POST", "/api/login", { email, password }),
  register: (email: string, password: string) =>
    request<{ email: string; csrfToken: string }>("POST", "/api/register", { email, password }),
  logout: () => request<void>("POST", "/api/logout"),
  sites: () => request<Site[]>("GET", "/api/sites"),
  site: (id: string) => request<Site>("GET", `/api/sites/${id}`),
  createSite: (s: SiteInput) => request<Site>("POST", "/api/sites", s),
  updateSite: (id: number, s: SiteInput) => request<Site>("PUT", `/api/sites/${id}`, s),
  deleteSite: (id: number) => request<void>("DELETE", `/api/sites/${id}`),
  production: (id: number) => request<Production>("GET", `/api/sites/${id}/production`),
  battery: (id: number, capacityKwh: number, annualUseKwh: number) =>
    request<BatteryResult>("GET", `/api/sites/${id}/battery?capacityKwh=${capacityKwh}&annualUseKwh=${annualUseKwh}`),
};
