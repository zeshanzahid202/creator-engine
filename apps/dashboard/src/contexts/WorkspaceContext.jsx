import React, { createContext, useContext, useState, useEffect, useCallback } from "react";
import { apiClient } from "../services/apiClient.js";
import { useAuth } from "./AuthContext.jsx";
import { useDashboardStore } from "../stores/useDashboardStore.js";

const WorkspaceContext = createContext(null);

export function WorkspaceProvider({ children }) {
  const { user } = useAuth();
  const [workspaces, setWorkspaces] = useState([]);
  const [activeWorkspace, setActiveWorkspaceState] = useState(null);
  const [userRole, setUserRole] = useState("owner");
  const [isLoading, setIsLoading] = useState(true);

  // Sync to zustand for components still reading from store
  const setStoreActiveWorkspace = useDashboardStore((s) => s.setActiveWorkspace);

  const fetchWorkspaces = useCallback(async () => {
    setIsLoading(true);
    try {
      const data = await apiClient.get("/workspaces/");
      const wsList = data.items || [];
      if (wsList.length > 0) {
        setWorkspaces(wsList);
        // Check if previously selected workspace exists
        const savedId = localStorage.getItem("unierax_active_workspace_id");
        const found = wsList.find((w) => w.id === savedId) || wsList[0];
        setActiveWorkspaceState(found);
        setUserRole(found.role || "owner");
        setStoreActiveWorkspace(found);
      } else {
        // Fallback default workspace
        const fallback = {
          id: "11111111-1111-1111-1111-111111111111",
          name: "Apex Media Agency",
          slug: "apex-media-agency",
          plan_type: "agency_pro",
          role: "owner"
        };
        setWorkspaces([fallback]);
        setActiveWorkspaceState(fallback);
        setUserRole("owner");
        setStoreActiveWorkspace(fallback);
      }
    } catch (err) {
      console.warn("[WorkspaceContext] Workspaces fetch failed or offline:", err.message);
      const fallback = {
        id: "11111111-1111-1111-1111-111111111111",
        name: "Apex Media Agency",
        slug: "apex-media-agency",
        plan_type: "agency_pro",
        role: "owner"
      };
      setWorkspaces([fallback]);
      setActiveWorkspaceState(fallback);
      setUserRole("owner");
      setStoreActiveWorkspace(fallback);
    }
    setIsLoading(false);
  }, [setStoreActiveWorkspace]);

  useEffect(() => {
    if (user) {
      fetchWorkspaces();
    }
  }, [user, fetchWorkspaces]);

  const selectWorkspace = (ws) => {
    setActiveWorkspaceState(ws);
    setUserRole(ws.role || "owner");
    localStorage.setItem("unierax_active_workspace_id", ws.id);
    setStoreActiveWorkspace(ws);
  };

  const createWorkspace = async ({ name, slug }) => {
    const newWs = await apiClient.post("/workspaces/", { name, slug });
    await fetchWorkspaces();
    selectWorkspace(newWs);
    return newWs;
  };

  return (
    <WorkspaceContext.Provider
      value={{
        workspaces,
        activeWorkspace,
        userRole,
        isLoading,
        selectWorkspace,
        createWorkspace,
        refreshWorkspaces: fetchWorkspaces
      }}
    >
      {children}
    </WorkspaceContext.Provider>
  );
}

export function useWorkspace() {
  const context = useContext(WorkspaceContext);
  if (!context) {
    throw new Error("useWorkspace must be used within a WorkspaceProvider");
  }
  return context;
}
