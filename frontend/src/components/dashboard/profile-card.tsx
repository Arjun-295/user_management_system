import { useAuth } from "@/lib/auth-context";
import ProfileError from "@/components/dashboard/profile-error";
import ProfileLoading from "@/components/dashboard/profile-loading";

export default function ProfileCard() {
  const { user, isLoading, profileError } = useAuth();

  if (isLoading) {
    return <ProfileLoading />;
  }

  if (profileError) {
    return <ProfileError message={profileError} />;
  }

  if (!user) {
    return <ProfileError message="Profile information is unavailable." />;
  }

  return (
    <section className="rounded-xl border bg-white p-6 shadow-sm">
      <h2 className="mb-5 text-lg font-semibold">Your Profile</h2>

      <dl className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div className="min-w-0">
          <p className="text-sm text-gray-500">User ID</p>
          <dd className="font-medium">{user.id}</dd>
        </div>

        <div className="min-w-0">
          <p className="text-sm text-gray-500">Email</p>
          <dd className="break-words font-medium">{user.email}</dd>
        </div>

        <div className="min-w-0">
          <p className="text-sm text-gray-500">Display Name</p>
          <dd className="break-words font-medium">
            {user.display_name || "Not provided"}
          </dd>
        </div>

        <div className="min-w-0">
          <p className="text-sm text-gray-500">Roles</p>
          <dd className="break-words font-medium">
            {user.roles.length ? user.roles.join(", ") : "No roles assigned"}
          </dd>
        </div>
      </dl>
    </section>
  );
}