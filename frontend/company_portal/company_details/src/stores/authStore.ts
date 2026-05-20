import { create } from "zustand";
import { persist } from "zustand/middleware";

interface AuthState {
  token: string | null;
  user: any | null;
  company: any | null;
  setAuth: (token: string, user: any, company: any) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      user: null,
      company: null,
      setAuth: (token, user, company) => set({ token, user, company }),
      logout: () => set({ token: null, user: null, company: null }),
    }),
    {
      name: "auth-storage",
    }
  )
);
