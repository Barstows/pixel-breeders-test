import axios from "axios";

// API CLIENT
// Centralizes the backend base URL used by the frontend.
const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
});

// AUTHORIZATION INTERCEPTOR
// Automatically attaches the JWT token to every protected API request.
// This avoids repeating Authorization header logic in each page/component.
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

export default api;