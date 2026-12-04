from pydantic import BaseModel


class DashboardStatsResponse(BaseModel):
    total_meetings: int
    total_meetings_change: float

    hours_recorded: float
    hours_recorded_change: float

    ai_summaries: int
    ai_summaries_change: float

    action_items: int
    action_items_change: float