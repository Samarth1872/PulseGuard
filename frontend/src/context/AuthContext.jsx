import React, { createContext, useContext, useEffect, useState } from 'react';
import { api, getStoredToken, setStoredToken } from '../api/client';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [patient, setPatient] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadSession = async () => {
    const token = getStoredToken();
    if (!token) {
      setPatient(null);
      setLoading(false);
      return;
    }
    try {
      const profile = await api.getProfile();
      setPatient(profile);
    } catch {
      setStoredToken(null);
      setPatient(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSession();
  }, []);

  const login = async (email, password) => {
    const data = await api.login({ email, password });
    setStoredToken(data.access_token);
    setPatient(data.patient);
    return data.patient;
  };

  const register = async (payload) => {
    const data = await api.register(payload);
    setStoredToken(data.access_token);
    setPatient(data.patient);
    return data.patient;
  };

  const logout = async () => {
    try {
      await api.logout();
    } catch {
      // ignore network/401 errors during logout
    }
    setStoredToken(null);
    setPatient(null);
  };

  const updateProfile = async (payload) => {
    const updated = await api.updateProfile(payload);
    setPatient(updated);
    return updated;
  };

  return (
    <AuthContext.Provider value={{ patient, loading, login, register, logout, updateProfile, reload: loadSession }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
