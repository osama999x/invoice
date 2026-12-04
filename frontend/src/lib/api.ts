export type InstallRow = {
  installId: string;
  computerName: string;
  osVersion: string;
  lastIp: string;
  status: "pending" | "trial" | "allowed" | "stopped";
  invoiceLimit: number;
  usedCount: number;
  remaining: number;
  lastSeenAt: string;
  createdAt?: string;
};

export type AdminRow = {
  id: string;
  name: string;
  email: string;
  role: "owner" | "admin";
  active: boolean;
  lastLoginAt: string | null;
  createdAt: string;
};

const base = () => {
  const configured = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:4000";
  if (typeof window === "undefined" || !configured.includes("127.0.0.1")) {
    return configured;
  }
  return `http://${window.location.hostname}:4000`;
};

export function apiUrl(path: string) {
  return `${base()}${path}`;
}

async function fail(response: Response, fallback: string): Promise<never> {
  let message = fallback;
  try {
    const body = (await response.json()) as { message?: string | string[] };
    if (Array.isArray(body.message)) message = body.message.join(" ");
    else if (body.message) message = body.message;
  } catch {
    message = fallback;
  }
  if (response.status === 401) throw new Error("unauthorized");
  throw new Error(message);
}

function authHeaders(token: string) {
  return { Authorization: `Bearer ${token}`, "Content-Type": "application/json" };
}

export async function login(email: string, password: string) {
  const response = await fetch(apiUrl("/auth/login"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!response.ok) await fail(response, "Email or password is wrong");
  const body = (await response.json()) as { accessToken: string };
  return body.accessToken;
}

export async function currentAdmin(token: string) {
  const response = await fetch(apiUrl("/auth/me"), { headers: authHeaders(token), cache: "no-store" });
  if (!response.ok) await fail(response, "Could not load your account");
  return (await response.json()) as AdminRow;
}

export async function listInstalls(token: string) {
  const response = await fetch(apiUrl("/installs"), { headers: authHeaders(token), cache: "no-store" });
  if (!response.ok) await fail(response, "Could not load PCs");
  return (await response.json()) as InstallRow[];
}

export async function updateLicense(
  token: string,
  installId: string,
  changes: { status?: InstallRow["status"]; invoiceLimit?: number },
) {
  const response = await fetch(apiUrl(`/licenses/${installId}`), {
    method: "PATCH",
    headers: authHeaders(token),
    body: JSON.stringify(changes),
  });
  if (!response.ok) await fail(response, "Could not update this PC");
  return (await response.json()) as InstallRow;
}

export async function listAdmins(token: string) {
  const response = await fetch(apiUrl("/admins"), { headers: authHeaders(token), cache: "no-store" });
  if (!response.ok) await fail(response, "Could not load admins");
  return (await response.json()) as AdminRow[];
}

export async function createAdmin(
  token: string,
  body: { name: string; email: string; password: string; role: AdminRow["role"] },
) {
  const response = await fetch(apiUrl("/admins"), {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify(body),
  });
  if (!response.ok) await fail(response, "Could not create this admin");
  return (await response.json()) as AdminRow;
}

export async function updateAdmin(
  token: string,
  id: string,
  changes: { name?: string; role?: AdminRow["role"]; active?: boolean; password?: string },
) {
  const response = await fetch(apiUrl(`/admins/${id}`), {
    method: "PATCH",
    headers: authHeaders(token),
    body: JSON.stringify(changes),
  });
  if (!response.ok) await fail(response, "Could not update this admin");
  return (await response.json()) as AdminRow;
}
