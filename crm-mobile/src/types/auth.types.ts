export interface User {
  id: number;
  username: string;
  name: string;
  role: string;
  avatar_url?: string;
  phone?: string;
  email?: string;
  department?: string;
  created_at?: string;
}

export interface LoginRequest {
  username: string;
  password: string;
  device_token?: string;
  platform?: 'ios' | 'android';
  device_id?: string;
}

export interface LoginResponse {
  token: string;
  refresh_token: string;
  user: User;
  expires_in: number;
}

export interface RegisterRequest {
  username: string;
  password: string;
  name: string;
  phone: string;
  email?: string;
}

export interface RefreshTokenRequest {
  refresh_token: string;
  device_id: string;
}
