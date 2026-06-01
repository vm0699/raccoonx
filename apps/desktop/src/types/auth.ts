export type UserProfile = {
  id: string;
  display_name: string;
  auth_provider: string;
  email: string | null;
  created_at?: string | null;
  updated_at?: string | null;
};

export type AuthResponse = {
  user: UserProfile;
};
