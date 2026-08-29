from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy import select

from app.db.session import async_session_factory
from app.models.link import Link
from app.services.cache import get_cached_long_url, set_cached_long_url
from app.services.kafka_producer import publish_click_event

router = APIRouter(tags=["redirect"])


@router.get("/{short_code}")
async def redirect_to_long_url(short_code: str, request: Request) -> RedirectResponse:
    long_url = await get_cached_long_url(short_code)

    if long_url is None:
        async with async_session_factory() as session:
            link = await session.scalar(select(Link).where(Link.short_code == short_code))
        if link is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")
        long_url = link.long_url
        await set_cached_long_url(short_code, long_url)

    await publish_click_event(
        short_code=short_code,
        ip_address=request.client.host if request.client else None,
        referrer=request.headers.get("referer"),
        user_agent=request.headers.get("user-agent"),
    )

    return RedirectResponse(url=long_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
