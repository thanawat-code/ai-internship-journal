import { api } from "@/lib/api";
import type {
  AuthResponse,
  Journal,
  JournalInput,
  JournalList,
  User,
} from "@/types";

export interface RegisterInput {
  name: string;
  email: string;
  password: string;
  university?: string;
  company?: string;
  position?: string;
}

export async function register(data: RegisterInput): Promise<AuthResponse> {
  const resp = await api.post<AuthResponse>("/auth/register", data);
  return resp.data;
}

export async function login(email: string, password: string): Promise<AuthResponse> {
  const resp = await api.post<AuthResponse>("/auth/login", { email, password });
  return resp.data;
}

export async function getMe(): Promise<User> {
  const resp = await api.get<User>("/users/me");
  return resp.data;
}

export async function updateMe(data: Partial<User>): Promise<User> {
  const resp = await api.patch<User>("/users/me", data);
  return resp.data;
}

export interface JournalQuery {
  page?: number;
  page_size?: number;
  search?: string;
  category?: string;
  skill?: string;
  tag?: string;
  date_from?: string;
  date_to?: string;
}

export async function listJournals(query: JournalQuery = {}): Promise<JournalList> {
  const params = Object.fromEntries(
    Object.entries(query).filter(([, v]) => v !== undefined && v !== ""),
  );
  const resp = await api.get<JournalList>("/journals", { params });
  return resp.data;
}

export async function getJournal(id: number): Promise<Journal> {
  const resp = await api.get<Journal>(`/journals/${id}`);
  return resp.data;
}

export async function createJournal(data: JournalInput): Promise<Journal> {
  const resp = await api.post<Journal>("/journals", data);
  return resp.data;
}

export async function updateJournal(
  id: number,
  data: Partial<JournalInput>,
): Promise<Journal> {
  const resp = await api.put<Journal>(`/journals/${id}`, data);
  return resp.data;
}

export async function deleteJournal(id: number): Promise<void> {
  await api.delete(`/journals/${id}`);
}
