export const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export type Building = {
  id: string;
  name: string;
  type: string;
  lat: number;
  lng: number;
  description: string;
  source: string;
};

export type RoutePlan = {
  origin: Building;
  destination: Building;
  distance_meters: number;
  eta_minutes: number;
  steps: string[];
  path: { lat: number; lng: number }[];
};

export type CanteenItem = {
  id: number;
  canteen: string;
  floor: number;
  window: string;
  dish: string;
  price: number;
  rating: number;
  tags: string[];
  value_score?: number;
};

export type Classroom = {
  id: number;
  building: string;
  room: string;
  capacity: number;
  status: string;
  features: string[];
  favorite_count: number;
};

export type ExpressStation = {
  id: number;
  provider: string;
  name: string;
  location: string;
  opening_hours: string;
  reminder_minutes: number;
};

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {}),
    },
    cache: "no-store",
  });
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json() as Promise<T>;
}
