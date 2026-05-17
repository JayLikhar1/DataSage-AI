import React, { createContext, useContext, useEffect, useState } from "react";
import { api, setSession, clearSession, getUser, getToken } from "./api";

const AuthCtx = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(getUser());
  const [loading, setLoading] = useState(!!getToken());

  useEffect(() => {
    let alive = true;
    if (getToken()) {
      api.get("/auth/me")
        .then((r) => alive && setUser(r.data))
        .catch(() => alive && (clearSession(), setUser(null)))
        .finally(() => alive && setLoading(false));
    }
    return () => { alive = false; };
  }, []);

  async function login(email, password) {
    const r = await api.post("/auth/login", { email, password });
    setSession(r.data.token, r.data.user);
    setUser(r.data.user);
  }
  async function signup(email, password, name) {
    const r = await api.post("/auth/signup", { email, password, name });
    setSession(r.data.token, r.data.user);
    setUser(r.data.user);
  }
  function logout() {
    clearSession();
    setUser(null);
  }

  return (
    <AuthCtx.Provider value={{ user, loading, login, signup, logout }}>
      {children}
    </AuthCtx.Provider>
  );
}

export const useAuth = () => useContext(AuthCtx);
