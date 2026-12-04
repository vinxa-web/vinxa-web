export type MeetingStatus =
  | "Ready"
  | "Processing"
  | "In progress";

export type Speaker = {
  name: string;
  initials: string;
  color: string;
};

export type Meeting = {
  id: string;
  title: string;
  date: string;
  duration: string;
  speakers: Speaker[];
  status: MeetingStatus;
  category: string;
  audioUrl?: string;
  audioType?: string;
};

export type CreateMeetingPayload = {
  title: string;
  category: string;
  consent_accepted: boolean;
};

export type UpdateMeetingPayload = {
  title?: string;
  category?: string;
  status?: string;
};