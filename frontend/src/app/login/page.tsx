import LoginForm from "@/components/auth/login-form";
import AuthGuard from "@/components/auth/auth-guard";
import Link from "next/link";

export default function LoginPage() {
  return (
    <AuthGuard access="guest">
      <main className="flex min-h-screen items-center justify-center bg-gray-50 p-4">
        <div className="w-full max-w-md rounded-xl border bg-white p-8 shadow-sm">
          <Link href="/" className="text-sm text-gray-500">
            ← Home
          </Link>

          <h1 className="mt-6 text-2xl font-bold">Welcome back</h1>
          <p className="mb-8 mt-2 text-sm text-gray-500">
            Sign in to your account
          </p>

          <LoginForm />
        </div>
      </main>
    </AuthGuard>
  );
}