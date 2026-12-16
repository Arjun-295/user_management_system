"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { registerUser } from "@/lib/api";

const schema = z.object({
  email: z.string().email("Enter a valid email"),
  username: z.string().min(1, "Username is required").max(50),
  full_name: z.string().max(100).optional(),
  password: z.string().min(8, "Minimum 8 characters"),
});

type FormData = z.infer<typeof schema>;

export default function RegisterForm() {
  const router = useRouter();
  const [error, setError] = useState("");

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({
    resolver: zodResolver(schema),
  });

  async function onSubmit(data: FormData) {
    try {
      setError("");
      await registerUser(data);
      router.push("/login");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Registration failed"
      );
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      {[
        { name: "full_name", label: "Full name", type: "text" },
        { name: "username", label: "Username", type: "text" },
        { name: "email", label: "Email", type: "email" },
        { name: "password", label: "Password", type: "password" },
      ].map((field) => (
        <div key={field.name}>
          <label className="mb-2 block text-sm font-medium">
            {field.label}
          </label>
          <input
            {...register(field.name as keyof FormData)}
            type={field.type}
            className="w-full rounded-lg border p-3"
          />
          {errors[field.name as keyof FormData] && (
            <p className="mt-1 text-sm text-red-600">
              {errors[field.name as keyof FormData]?.message}
            </p>
          )}
        </div>
      ))}

      {error && <p className="text-sm text-red-600">{error}</p>}

      <button
        disabled={isSubmitting}
        className="w-full rounded-lg bg-blue-600 p-3 font-medium text-white disabled:opacity-50"
      >
        {isSubmitting ? "Creating account..." : "Create account"}
      </button>

      <p className="text-center text-sm text-gray-600">
        Already registered?{" "}
        <Link href="/login" className="text-blue-600">
          Sign in
        </Link>
      </p>
    </form>
  );
}