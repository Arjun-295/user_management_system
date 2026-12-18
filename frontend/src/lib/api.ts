import type {
  LoginResponse,
  RegisterPayload,
  UserProfile,
  AdminUser,
} from "@/types/auth";

const API_URL = process.env.NEXT_PUBLIC_API_BASE_URL;

async function getError(response: Response) {
  const data = await response.json().catch(() => null);
  return data?.detail || "Something went wrong";
}

export async function loginUser(
  email: string,
  password: string
): Promise<LoginResponse> {
  const body = new URLSearchParams({
    username: email,
    password,
  });

  const response = await fetch(`${API_URL}/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
    body,
  });

  if (!response.ok) {
    throw new Error(await getError(response));
  }

  return response.json();
}

export async function registerUser(payload: RegisterPayload) {
  const response = await fetch(`${API_URL}/auth/register`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(await getError(response));
  }

  return response.json();
}

export async function getUserProfile(
  token: string
): Promise<UserProfile> {
  const response = await fetch(`${API_URL}/users/profile`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(await getError(response));
  }

  return response.json();
}

export async function getAdminUsers(token: string): Promise<AdminUser[]> {
  const response = await fetch(`${API_URL}/users`, {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (!response.ok) {
    throw new Error(await getError(response));
  }

  return response.json();
}

export async function logoutUser(token: string) {
  const response = await fetch(`${API_URL}/auth/logout`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

  if (!response.ok) {
    throw new Error(await getError(response));
  }
}