export interface UserProfile {
  id: number;
  email: string;
  display_name: string | null;
  roles: string[];
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface JwtSessionClaims {
  iat: number;
  exp: number;
  jti: string;
  token_type: string;
}

export interface AdminUser {
  id: number;
  email: string;
  username: string;
  full_name: string | null;
  is_active: boolean;
  roles: string[];
  permissions: string[];
}

export interface RegisterPayload {
  email: string;
  username: string;
  password: string;
  full_name?: string;
}