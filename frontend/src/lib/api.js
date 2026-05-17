import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
export const API = `${BACKEND_URL}/api`;

export const api = axios.create({ baseURL: API });

api.interceptors.request.use((cfg) => {
  const t = localStorage.getItem("ds_token");
  if (t) cfg.headers.Authorization = `Bearer ${t}`;
  return cfg;
});

export function getToken() {
  return localStorage.getItem("ds_token");
}
export function setSession(token, user) {
  localStorage.setItem("ds_token", token);
  localStorage.setItem("ds_user", JSON.stringify(user));
}
export function clearSession() {
  localStorage.removeItem("ds_token");
  localStorage.removeItem("ds_user");
}
export function getUser() {
  try {
    return JSON.parse(localStorage.getItem("ds_user") || "null");
  } catch {
    return null;
  }
}
