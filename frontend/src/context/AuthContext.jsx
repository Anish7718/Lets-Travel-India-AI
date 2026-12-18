import { createContext, useContext, useEffect, useState } from "react";
import { authAPI, tokenStorage } from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const restoreSession = async () => {
      if (!tokenStorage.getAccessToken()) {
        setLoading(false);
        return;
      }

      try {
        const profile = await authAPI.me();
        setUser(profile);
      } catch {
        tokenStorage.clear();
      } finally {
        setLoading(false);
      }
    };

    restoreSession();
  }, []);

  const login = async (email, password) => {
    await authAPI.login({ email, password });

    try {
      const profile = await authAPI.me();
      setUser(profile);
      return profile;
    } catch (error) {
      tokenStorage.clear();
      throw error;
    }
  };

  const register = async (fullName, email, password) => {
    await authAPI.register({
      full_name: fullName,
      email,
      password,
    });

    return login(email, password);
  };

  const logout = () => {
    tokenStorage.clear();
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{ user, loading, login, register, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }

  return context;
}
