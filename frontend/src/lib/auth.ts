import { TOKEN_KEY } from "./constants";

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

function decodePayload(): Record<string, unknown> | null {
  const token = getToken();
  if (!token) return null;
  try {
    const payload = token.split(".")[1];
    return JSON.parse(atob(payload));
  } catch {
    return null;
  }
}

export function getCustomerId(): string | null {
  const payload = decodePayload();
  return (payload?.sub as string) ?? null;
}

export function getRole(): string | null {
  const payload = decodePayload();
  return (payload?.role as string) ?? null;
}

export function isTokenExpired(): boolean {
  const payload = decodePayload();
  if (!payload?.exp) return true;
  return Date.now() / 1000 > (payload.exp as number);
}
