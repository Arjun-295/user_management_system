"use client";

import AuthGuard from "@/components/auth/auth-guard";
import DashboardHeader from "@/components/layout/dashboard-header";
import ProfileCard from "@/components/dashboard/profile-card";
import UsersCard from "@/components/dashboard/users-card";
import { useAuth } from "@/lib/auth-context";

export default function DashboardPage() {
  return (
    <AuthGuard access="authenticated">
      <DashboardContent />
    </AuthGuard>
  );
}

function DashboardContent() {
  const { user } = useAuth();

  if (!user) {
    return null;
  }

  return (
    <main className="min-h-screen bg-gray-50">
      <DashboardHeader />

      <div className="mx-auto max-w-5xl space-y-6 p-6">
        <h1 className="text-3xl font-bold">Dashboard</h1>

        <div className="grid grid-cols-1 gap-6">
          <ProfileCard />
          <UsersCard />
        </div>
      </div>
    </main>
  );
}