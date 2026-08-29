from pydantic import BaseModel


class ClicksByDay(BaseModel):
    date: str
    clicks: int


class CountByLabel(BaseModel):
    label: str
    clicks: int


class LinkAnalytics(BaseModel):
    link_id: int
    short_code: str
    total_clicks: int
    clicks_by_day: list[ClicksByDay]
    top_referrers: list[CountByLabel]
