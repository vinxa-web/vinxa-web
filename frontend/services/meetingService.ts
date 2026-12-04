
import { api } from "@/lib/api";

import type {
  Meeting,
  CreateMeetingPayload,
  UpdateMeetingPayload,
} from "@/types/meeting";

export const meetingService = {

  // Fetch all meetings
  getAll: async (): Promise<Meeting[]> => {
    return api.get<Meeting[]>("/meetings");
  },

  // Fetch one meeting
  getById: async (id: string): Promise<Meeting> => {
    return api.get<Meeting>(`/meetings/${id}`);
  },

  // Create meeting
  create: async (
    payload: CreateMeetingPayload
  ): Promise<Meeting> => {
    return api.post<Meeting>("/meetings", payload);
  },

  // Update meeting
  update: async (
    id: string,
    payload: UpdateMeetingPayload
  ): Promise<Meeting> => {
    return api.patch<Meeting>(
      `/meetings/${id}`,
      payload
    );
  },

  // Delete meeting
  delete: async (id: string): Promise<void> => {
    return api.delete<void>(`/meetings/${id}`);
  },
  
  // getDashboardStats
  getDashboardStats: async (): Promise<DashboardStats> => {
  return api.get<DashboardStats>("/dashboard/stats");
},

  

};

export type DashboardStats = {
  total_meetings: number;
  total_meetings_change: number;

  hours_recorded: number;
  hours_recorded_change: number;

  ai_summaries: number;
  ai_summaries_change: number;

  action_items: number;
  action_items_change: number;
};