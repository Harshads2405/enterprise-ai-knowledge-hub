const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

export type LoginRequest = {
  email: string;
  password: string;
};

export function getAuthHeaders(): Record<string, string> {
  if (typeof window === "undefined") {
    return {};
  }

  const token = window.sessionStorage.getItem("access_token");
  return token ? { Authorization: `Bearer ${token}` } : {};
}

export function clearSession(): void {
  if (typeof window === "undefined") {
    return;
  }

  window.sessionStorage.removeItem("access_token");
  document.cookie = "access_token=; Max-Age=0; path=/";
}

export function hasValidSession(): boolean {
  if (typeof window === "undefined") {
    return false;
  }

  const token = window.sessionStorage.getItem("access_token");

  if (!token) {
    return false;
  }

  try {
    const payload = JSON.parse(window.atob(token.split(".")[1])) as {
      exp?: number;
    };

    if (payload.exp && payload.exp * 1000 <= Date.now()) {
      clearSession();
      return false;
    }

    return true;
  } catch {
    clearSession();
    return false;
  }
}

export async function login(payload: LoginRequest): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/v1/auth/login`, {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    let message = `Login failed with status ${response.status}.`;

    try {
      const errorBody = await response.json();

      if (typeof errorBody?.detail === "string") {
        message = errorBody.detail;
      }
    } catch {
      // Keep the default error message.
    }

    throw new Error(message);
  }

  const body = (await response.json()) as { access_token: string };
  window.sessionStorage.setItem("access_token", body.access_token);
}
