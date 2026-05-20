import { useAuthStore } from "../stores/authStore";

const API_BASE_URL = "/api/v1";

interface FetchOptions extends RequestInit {
  params?: Record<string, string>;
}

export const apiClient = async (endpoint: string, options: FetchOptions = {}) => {
  const { token } = useAuthStore.getState();
  
  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  if (headers["Content-Type"] === "none") {
    delete (headers as any)["Content-Type"];
  }

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const url = new URL(`${API_BASE_URL}${endpoint.startsWith("/") ? endpoint : `/${endpoint}`}`, window.location.origin);
  
  if (options.params) {
    Object.keys(options.params).forEach(key => url.searchParams.append(key, options.params![key]));
  }

  const response = await fetch(url.toString(), {
    ...options,
    headers,
  });

  if (response.status === 401) {
    // Optional: Handle auto-logout or token refresh here
    // useAuthStore.getState().logout();
  }

  return response;
};
