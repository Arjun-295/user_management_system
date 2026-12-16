"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";

type AuthGuardProps = {
  access: "authenticated" | "guest";
  children: React.ReactNode;
};

export default function AuthGuard({
  access,
  children,
}: AuthGuardProps) {
  const { user, isLoading } = useAuth();
  const router = useRouter();

  const redirectTo =
    access === "authenticated"
      ? user
        ? null
        : "/login"
      : user
        ? "/dashboard"
        : null;

  useEffect(() => {
    if (!isLoading && redirectTo) {
      router.replace(redirectTo);
    }
  }, [isLoading, redirectTo, router]);

  if (isLoading || redirectTo) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        Loading...
      </div>
    );
  }

  return children;
}
