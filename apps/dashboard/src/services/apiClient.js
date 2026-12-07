/**
 * UniEraX Creator Engine - Centralized HTTP API Client
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

class ApiClient {
  constructor(baseUrl) {
    this.baseUrl = baseUrl;
  }

  getToken() {
    return localStorage.getItem("unierax_auth_token");
  }

  setToken(token) {
    if (token) {
      localStorage.setItem("unierax_auth_token", token);
    } else {
      localStorage.removeItem("unierax_auth_token");
    }
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseUrl}${endpoint}`;
    const token = this.getToken();

    const headers = {
      "Content-Type": "application/json",
      ...(options.headers || {})
    };

    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    try {
      const response = await fetch(url, {
        ...options,
        headers
      });

      const data = await response.json().catch(() => null);

      if (!response.ok) {
        const errorMsg = data?.error?.message || data?.detail || `HTTP Error ${response.status}`;
        const error = new Error(errorMsg);
        error.status = response.status;
        error.details = data;
        throw error;
      }

      return data;
    } catch (err) {
      // Offline fallback / network error
      if (err.name === "TypeError" && err.message.includes("fetch")) {
        console.warn(`[API Offline] Failed to reach backend at ${url}. Running in local mode.`);
      }
      throw err;
    }
  }

  get(endpoint, options = {}) {
    return this.request(endpoint, { ...options, method: "GET" });
  }

  post(endpoint, body, options = {}) {
    return this.request(endpoint, {
      ...options,
      method: "POST",
      body: JSON.stringify(body)
    });
  }

  patch(endpoint, body, options = {}) {
    return this.request(endpoint, {
      ...options,
      method: "PATCH",
      body: JSON.stringify(body)
    });
  }

  delete(endpoint, options = {}) {
    return this.request(endpoint, { ...options, method: "DELETE" });
  }

  upload(endpoint, formData, onProgress = null) {
    const url = `${this.baseUrl}${endpoint}`;
    const token = this.getToken();

    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      xhr.open("POST", url, true);

      if (token) {
        xhr.setRequestHeader("Authorization", `Bearer ${token}`);
      }

      if (onProgress && xhr.upload) {
        xhr.upload.onprogress = (e) => {
          if (e.lengthComputable) {
            const percent = Math.round((e.loaded / e.total) * 100);
            onProgress(percent, e.loaded, e.total);
          }
        };
      }

      xhr.onload = () => {
        let data = null;
        try {
          data = JSON.parse(xhr.responseText);
        } catch (_) {}

        if (xhr.status >= 200 && xhr.status < 300) {
          resolve(data);
        } else {
          const msg = data?.error?.message || data?.detail || `HTTP Error ${xhr.status}`;
          const err = new Error(msg);
          err.status = xhr.status;
          err.details = data;
          reject(err);
        }
      };

      xhr.onerror = () => {
        reject(new Error("Network connection error during upload."));
      };

      xhr.send(formData);
    });
  }
}

export const apiClient = new ApiClient(API_BASE_URL);
