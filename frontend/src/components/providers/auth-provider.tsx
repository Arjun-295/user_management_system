"use client";

import { useEffect, useState } from "react";
import { AuthContext } from "@/lib/auth-context";
import {
  getUserProfile,
  loginUser,
  logoutUser,
} from "@/lib/api";
import type { UserProfile } from "@/types/auth";

const TOKEN_KEY = "access_token";

export default function AuthProvider({
  children,
}: {
  children: React.ReactNode;
}) {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [profileError, setProfileError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    async function restoreSession() {
      const token = sessionStorage.getItem(TOKEN_KEY);

      if (!token) {
        if (active) setIsLoading(false);
        return;
      }

      if (active) setAccessToken(token);

      try {
        const profile = await getUserProfile(token);

        if (active) {
          setUser(profile);
          setProfileError(null);
        }
      } catch (error) {
        sessionStorage.removeItem(TOKEN_KEY);
        if (active) {
          setUser(null);
          setAccessToken(null);
          setProfileError(
            error instanceof Error
              ? error.message
              : "Unable to load your profile."
          );
        }
      } finally {
        if (active) setIsLoading(false);
      }
    }

    restoreSession();

    return () => {
      active = false;
    };
  }, []);

  async function login(email: string, password: string) {
    const result = await loginUser(email, password);

    sessionStorage.setItem(TOKEN_KEY, result.access_token);
    setAccessToken(result.access_token);
    setProfileError(null);

    try {
      const profile = await getUserProfile(result.access_token);
      setUser(profile);
    } catch (error) {
      sessionStorage.removeItem(TOKEN_KEY);
      setAccessToken(null);
      setUser(null);
      setProfileError(
        error instanceof Error
          ? error.message
          : "Unable to load your profile."
      );
      throw error;
    }
  }

  async function logout() {
    const token = sessionStorage.getItem(TOKEN_KEY);

    try {
      if (token) await logoutUser(token);
    } finally {
      sessionStorage.removeItem(TOKEN_KEY);
      setAccessToken(null);
      setUser(null);
      setProfileError(null);
    }
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        accessToken,
        isLoading,
        profileError,
        isAdmin: user?.roles.includes("admin") ?? false,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}