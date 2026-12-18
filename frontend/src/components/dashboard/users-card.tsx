"use client";

import { useEffect, useState } from "react";
import { getAdminUsers } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import type { AdminUser } from "@/types/auth";

export default function UsersCard() {
  const { accessToken, isAdmin } = useAuth();
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (!accessToken) {
      return;
    }

    const token = accessToken;
    let active = true;

    async function loadUsers() {
      try {
        const response = await getAdminUsers(token);
        if (active) setUsers(response);
      } catch (cause) {
        if (active) {
          setError(
            cause instanceof Error
              ? cause.message
              : "Unable to load users.",
          );
        }
      } finally {
        if (active) setIsLoading(false);
      }
    }

    loadUsers();
    return () => {
      active = false;
    };
  }, [accessToken, isAdmin]);

  if (!isAdmin || !accessToken) {
    return null;
  }

  if (isLoading) {
    return (
      <section className="rounded-xl border bg-white p-6 shadow-sm">
        <p role="status" className="text-sm text-gray-500">
          Loading users...
        </p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="rounded-xl border bg-white p-6 shadow-sm">
        <p role="alert" className="text-sm text-red-600">
          {error}
        </p>
      </section>
    );
  }

  return (
    <section className="rounded-xl border bg-white p-6 shadow-sm">
      <div className="mb-5">
        <h2 className="text-lg font-semibold">Users</h2>
        <p className="mt-1 text-sm text-gray-500">
          Registered users, roles, and permissions
        </p>
      </div>

      <div className="space-y-4">
        {users.map((user) => (
          <article
            key={user.id}
            className="rounded-lg border p-4"
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h3 className="font-semibold">
                  {user.full_name || user.username}
                </h3>
                <p className="text-sm text-gray-500">
                  Username: {user.username}
                </p>
                <p className="break-all text-sm text-gray-500">
                  Email: {user.email}
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                {user.roles.map((role) => (
                  <span
                    key={role}
                    className="rounded-full bg-blue-100 px-2.5 py-1 text-xs font-medium text-blue-800"
                  >
                    {role}
                  </span>
                ))}
              </div>
            </div>

            <div className="mt-4">
              <p className="mb-2 text-sm font-medium text-gray-700">
                Permissions
              </p>
              <div className="flex flex-wrap gap-2">
                {user.permissions.map((permission) => (
                  <span
                    key={permission}
                    className="rounded-md bg-gray-100 px-2 py-1 font-mono text-xs text-gray-700"
                  >
                    {permission}
                  </span>
                ))}
              </div>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
