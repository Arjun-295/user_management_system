"use client";

import { useRouter } from "next/navigation";
import { LogOut } from "lucide-react";
import { useAuth } from "@/lib/auth-context";
import SessionInfo from "@/components/dashboard/session-info";

export default function DashboardHeader() {
  const { logout } = useAuth();
  const router = useRouter();

  async function handleLogout() {
    try {
      await logout();
    } finally {
      router.replace("/login");
    }
  }

  return (
    <header className="flex items-center justify-between gap-4 border-b bg-white px-6 py-4">
      <h1 className="font-semibold">User Management System</h1>

      <div className="flex shrink-0 items-center gap-2">
        <SessionInfo />
        <button
          onClick={handleLogout}
          className="flex items-center gap-2 rounded-lg border px-4 py-2 text-sm hover:bg-gray-50"
        >
          <LogOut size={16} />
          Logout
        </button>
      </div>
    </header>
  );
}