import { useCallback, useSyncExternalStore } from "react";
import { getToken, setToken, clearToken, getCustomerId, isTokenExpired } from "../lib/auth";
import { api } from "../lib/api";
import { TOKEN_KEY } from "../lib/constants";

function subscribe(callback: () => void) {
  const handler = (e: StorageEvent) => {
    if (e.key === TOKEN_KEY) callback();
  };
  window.addEventListener("storage", handler);
  return () => window.removeEventListener("storage", handler);
}

let tokenSnapshot = getToken();

function getSnapshot() {
  const current = getToken();
  if (current !== tokenSnapshot) {
    tokenSnapshot = current;
  }
  return tokenSnapshot;
}

export function useAuth() {
  const token = useSyncExternalStore(subscribe, getSnapshot);
  const customerId = getCustomerId();
  const isAuthenticated = !!token && !isTokenExpired();

  const login = useCallback(async (customerId: string) => {
    const data = await api.post<{ token: string }>(`/dev/token?customer_id=${encodeURIComponent(customerId)}&role=admin`);
    setToken(data.token);
    tokenSnapshot = data.token;
  }, []);

  const logout = useCallback(() => {
    clearToken();
    tokenSnapshot = null;
    window.location.href = "/login";
  }, []);

  return { token, customerId, isAuthenticated, login, logout };
}
