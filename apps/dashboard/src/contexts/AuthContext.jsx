import React, { createContext, useContext, useState, useEffect, useCallback } from "react";
import { apiClient } from "../services/apiClient.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [profile, setProfile] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [onboardingOpen, setOnboardingOpen] = useState(false);
  const [authModalOpen, setAuthModalOpen] = useState(false);

  const initAuth = useCallback(async () => {
    setIsLoading(true);
    const token = apiClient.getToken();
    if (token) {
      try {
        const res = await apiClient.get("/auth/me");
        const p = res?.data ?? res;
        setUser({ id: p.id, email: p.email });
        setProfile(p);
        if (p && !p.onboarding_completed) {
          setOnboardingOpen(true);
        }
      } catch (_err) {
        apiClient.setToken(null);
        setUser(null);
        setProfile(null);
        setAuthModalOpen(true);
      }
    } else {
      setUser(null);
      setProfile(null);
      setAuthModalOpen(true);
    }
    setIsLoading(false);
  }, []);

  useEffect(() => {
    initAuth();
  }, [initAuth]);

  const login = async (email, password) => {
    setIsLoading(true);
    try {
      const resp = await apiClient.post("/auth/login", { email, password });
      const payload = resp?.data ?? resp;
      apiClient.setToken(payload.access_token);
      const me = await apiClient.get("/auth/me");
      const p = me?.data ?? me;
      setUser({ id: p.id, email: p.email });
      setProfile(p);
      if (p && !p.onboarding_completed) {
        setOnboardingOpen(true);
      }
      setIsLoading(false);
      return { success: true, user: { id: p.id, email: p.email } };
    } catch (err) {
      setIsLoading(false);
      throw err;
    }
  };

  const register = async (email, password, full_name) => {
    setIsLoading(true);
    try {
      const resp = await apiClient.post("/auth/register", {
        email,
        password,
        full_name: full_name || email.split("@")[0]
      });
      const payload = resp?.data ?? resp;
      apiClient.setToken(payload.access_token);
      const me = await apiClient.get("/auth/me");
      const p = me?.data ?? me;
      setUser({ id: p.id, email: p.email });
      setProfile(p);
      setOnboardingOpen(true);
      setIsLoading(false);
      return { success: true, user: { id: p.id, email: p.email } };
    } catch (err) {
      setIsLoading(false);
      throw err;
    }
  };

  const logout = async () => {
    try {
      await apiClient.post("/auth/logout", {});
    } catch (_) {
      // Clear local session even if backend unreachable
    }
    apiClient.setToken(null);
    setUser(null);
    setProfile(null);
    setAuthModalOpen(true);
  };

  const completeOnboarding = async (data) => {
    try {
      const updated = await apiClient.post("/auth/onboarding", data);
      setProfile(updated);
      setOnboardingOpen(false);
      return updated;
    } catch (err) {
      console.error("[AuthContext] Onboarding update error:", err);
      // Fallback local update
      setProfile((prev) => ({
        ...prev,
        creator_type: data.creator_type,
        onboarding_completed: true
      }));
      setOnboardingOpen(false);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        profile,
        isAuthenticated: !!user,
        isLoading,
        onboardingOpen,
        setOnboardingOpen,
        authModalOpen,
        setAuthModalOpen,
        login,
        register,
        logout,
        completeOnboarding,
        refreshUser: initAuth
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
