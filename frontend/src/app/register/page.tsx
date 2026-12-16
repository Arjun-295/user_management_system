import RegisterForm from "@/components/auth/register-form";
import AuthGuard from "@/components/auth/auth-guard";

export default function RegisterPage() {
  return (
    <AuthGuard access="guest">
      <main className="flex min-h-screen items-center justify-center bg-gray-50 p-4">
        <div className="w-full max-w-md rounded-xl border bg-white p-8 shadow-sm">
          <h1 className="text-2xl font-bold">Create an account</h1>
          <p className="mb-8 mt-2 text-sm text-gray-500">
            Register to access the User Management System
          </p>

          <RegisterForm />
        </div>
      </main>
    </AuthGuard>
  );
}