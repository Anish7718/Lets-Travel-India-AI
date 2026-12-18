const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

const TOKEN_KEY = "ltia_access_token";
const REFRESH_TOKEN_KEY = "ltia_refresh_token";

export const tokenStorage = {
  getAccessToken: () => localStorage.getItem(TOKEN_KEY),
  getRefreshToken: () => localStorage.getItem(REFRESH_TOKEN_KEY),

  saveTokens: (tokens) => {
    localStorage.setItem(TOKEN_KEY, tokens.access_token);
    localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
  },

  clear: () => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(REFRESH_TOKEN_KEY);
  },
};

async function request(endpoint, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  const token = tokenStorage.getAccessToken();

  if (token && !options.skipAuth) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const detail = data.detail;
    const message =
      typeof detail === "string"
        ? detail
        : Array.isArray(detail)
          ? detail.map((item) => item.msg).join(", ")
          : `Request failed (${response.status})`;

    throw new Error(message);
  }

  return data;
}

export const authAPI = {
  register: (payload) =>
    request("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
      skipAuth: true,
    }),

  login: async (payload) => {
    const tokens = await request("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
      skipAuth: true,
    });

    tokenStorage.saveTokens(tokens);
    return tokens;
  },

  me: () => request("/auth/me"),

  refresh: async () => {
    const refreshToken = tokenStorage.getRefreshToken();

    if (!refreshToken) {
      throw new Error("Session expired. Please log in again.");
    }

    const tokens = await request("/auth/refresh", {
      method: "POST",
      body: JSON.stringify({ refresh_token: refreshToken }),
      skipAuth: true,
    });

    tokenStorage.saveTokens(tokens);
    return tokens;
  },

  logout: () => {
    tokenStorage.clear();
  },
};

export const itineraryAPI = {
  generate: (payload) =>
    request("/itineraries/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getAll: () => request("/itineraries/"),

  getById: (planId) => request(`/itineraries/${planId}`),

  delete: (planId) =>
    request(`/itineraries/${planId}`, {
      method: "DELETE",
    }),
};

export const healthAPI = {
  check: () => request("/health", { skipAuth: true }),
};
