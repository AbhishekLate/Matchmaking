import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { apiGet, apiPost } from "../api/client";
import type { TokenPair, UserPublic } from "../types/api";

interface AuthState {
  user: UserPublic | null;
  loading: boolean;
  loginWithOtp: (phone: string, otp: string) => Promise<void>;
  requestOtp: (phone: string) => Promise<string | null>;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthState | null>(null);

function storeTokens(tokens: TokenPair) {
  localStorage.setItem("access_token", tokens.access_token);
  localStorage.setItem("refresh_token", tokens.refresh_token);
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserPublic | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      setUser(null);
      return;
    }
    const me = await apiGet<UserPublic>("/api/v1/users/me");
    setUser(me);
  }, []);

  useEffect(() => {
    refreshUser()
      .catch(() => {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, [refreshUser]);

  const requestOtp = useCallback(async (phone: string) => {
    const res = await apiPost<{ message: string; dev_otp: string | null }>(
      "/api/v1/auth/otp/request",
      { phone },
    );
    return res.dev_otp;
  }, []);

  const loginWithOtp = useCallback(
    async (phone: string, otp: string) => {
      const tokens = await apiPost<TokenPair>("/api/v1/auth/otp/verify", { phone, otp });
      storeTokens(tokens);
      await refreshUser();
    },
    [refreshUser],
  );

  const logout = useCallback(() => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ user, loading, loginWithOtp, requestOtp, logout, refreshUser }),
    [user, loading, loginWithOtp, requestOtp, logout, refreshUser],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}