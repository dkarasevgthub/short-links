from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_session
from app.models.click_event import ClickEvent
from app.models.link import Link
from app.models.user import User
from app.schemas.analytics import ClicksByDay, CountByLabel, LinkAnalytics

router = APIRouter(prefix="/links", tags=["analytics"])


@router.get("/{link_id}/analytics", response_model=LinkAnalytics)
async def get_link_analytics(
    link_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> LinkAnalytics:
    link = await session.get(Link, link_id)
    if link is None or link.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")

    total_clicks = await session.scalar(
        select(func.count()).select_from(ClickEvent).where(ClickEvent.link_id == link_id)
    )

    day_col = func.date(ClickEvent.clicked_at)
    by_day_rows = (
        await session.execute(
            select(day_col.label("day"), func.count().label("clicks"))
            .where(ClickEvent.link_id == link_id)
            .group_by(day_col)
            .order_by(day_col)
        )
    ).all()

    referrer_rows = (
        await session.execute(
            select(ClickEvent.referrer, func.count().label("clicks"))
            .where(ClickEvent.link_id == link_id, ClickEvent.referrer.is_not(None))
            .group_by(ClickEvent.referrer)
            .order_by(func.count().desc())
            .limit(10)
        )
    ).all()

    return LinkAnalytics(
        link_id=link.id,
        short_code=link.short_code,
        total_clicks=total_clicks or 0,
        clicks_by_day=[ClicksByDay(date=str(row.day), clicks=row.clicks) for row in by_day_rows],
        top_referrers=[CountByLabel(label=row.referrer, clicks=row.clicks) for row in referrer_rows],
    )
