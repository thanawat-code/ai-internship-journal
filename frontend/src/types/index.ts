export const CATEGORIES = [
  "Development",
  "Networking",
  "DevOps",
  "Security",
  "Documentation",
  "Research",
  "Meeting",
  "Other",
] as const;

export type Category = (typeof CATEGORIES)[number];

export interface User {
  id: number;
  name: string;
  email: string;
  university?: string | null;
  company?: string | null;
  position?: string | null;
  internship_start?: string | null;
  internship_end?: string | null;
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface AuthResponse {
  user: User;
  tokens: TokenPair;
}

export interface Named {
  id: number;
  name: string;
}

export interface Summary {
  short_summary: string;
  professional_summary: string;
}

export interface Journal {
  id: number;
  user_id: number;
  title: string;
  content: string;
  date: string;
  hours: number;
  category: Category;
  summary?: Summary | null;
  skills: Named[];
  tags: Named[];
}

export interface JournalList {
  items: Journal[];
  total: number;
  page: number;
  page_size: number;
}

export interface JournalInput {
  title: string;
  content: string;
  date: string;
  hours: number;
  category: Category;
  tags?: string[];
}
