import React, { createContext, useContext, useState, useEffect } from 'react';
import { authService } from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Verifies the stored token against the backend gracefully
  useEffect(() => {
    const verifyToken = async () => {
      try {
        const token = localStorage.getItem('access_token');
        if (token) {
          const userData = await authService.getCurrentUser();
          setUser(userData);
        }
      } catch (error) {
        console.warn("Token expired or invalid. Please login again.");
        authService.logout();
      } finally {
        setLoading(false);
      }
    };
    verifyToken();
  }, []);

  /**
   * Login handler — backend returns AuthResponse:
   *   { success, message, user: UserResponse, tokens: TokenPair }
   * We extract tokens from `tokens` and user from `user`.
   */
  const login = async (email, password) => {
    const data = await authService.login(email, password);

    // Backend AuthResponse wraps tokens inside `tokens` object
    const tokens = data.tokens || data;
    const userData = data.user || null;

    if (tokens.access_token) {
      localStorage.setItem('access_token', tokens.access_token);
    }
    if (tokens.refresh_token) {
      localStorage.setItem('refresh_token', tokens.refresh_token);
    }

    // If user object is in the response, use it; otherwise fetch from /me
    if (userData) {
      setUser(userData);
    } else {
      const me = await authService.getCurrentUser();
      setUser(me);
    }
  };

  const logout = () => {
    authService.logout();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
