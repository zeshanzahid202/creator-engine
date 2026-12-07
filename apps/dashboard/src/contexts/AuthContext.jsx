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
        const data = await apiClient.get("/auth/me");
        setUser(data.user);
        setProfile(data.profile);
        if (data.profile && !data.profile.onboarding_completed) {
          setOnboardingOpen(true);
        }
      } catch (err) {
        console.warn("[AuthContext] Token validation failed or server offline:", err.message);
        // Fallback to local offline creator state if server can't be reached
        setUser({
          id: "00000000-0000-0000-0000-000000000001",
          email: "creator@unierax.local",
          role: "owner"
        });
        setProfile({
          id: "00000000-0000-0000-0000-000000000001",
          full_name: "Muhammad Zeshan",
          creator_type: "content_creator",
          onboarding_completed: true
        });
      }
    } else {
      // Default initial session for immediate workspace exploration
      setUser({
        id: "00000000-0000-0000-0000-000000000001",
        email: "zeshan@unierax.com",
        role: "owner"
      });
      setProfile({
        id: "00000000-0000-0000-0000-000000000001",
        full_name: "Muhammad Zeshan",
        creator_type: "video_editor",
        onboarding_completed: true
      });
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
      apiClient.setToken(resp.access_token);
      setUser(resp.user);
      setProfile(resp.profile);
      if (resp.profile && !resp.profile.onboarding_completed) {
        setOnboardingOpen(true);
      }
      setIsLoading(false);
      return { success: true, user: resp.user };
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
      apiClient.setToken(resp.access_token);
      setUser(resp.user);
      setProfile(resp.profile);
      setOnboardingOpen(true);
      setIsLoading(false);
      return { success: true, user: resp.user };
    } catch (err) {
      setIsLoading(false);
      throw err;
    }
  };

  const logout = () => {
    apiClient.setToken(null);
    setUser(null);
    setProfile(null);
    // Reset to local guest mode
    initAuth();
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
