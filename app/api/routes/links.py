from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import settings
from app.db.session import get_session
from app.models.link import Link
from app.models.user import User
from app.schemas.link import LinkCreate, LinkRead
from app.services.cache import invalidate_cached_long_url, set_cached_long_url
from app.services.shortener import generate_short_code

router = APIRouter(prefix="/links", tags=["links"])


def _to_read_model(link: Link) -> LinkRead:
    return LinkRead(
        id=link.id,
        short_code=link.short_code,
        long_url=link.long_url,
        created_at=link.created_at,
        short_url=f"{settings.base_url}/{link.short_code}",
    )


@router.post("", response_model=LinkRead, status_code=status.HTTP_201_CREATED)
async def create_link(
    payload: LinkCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> LinkRead:
    long_url = str(payload.long_url)

    short_code = generate_short_code()
    while await session.scalar(select(Link).where(Link.short_code == short_code)):
        short_code = generate_short_code()

    link = Link(short_code=short_code, long_url=long_url, owner_id=current_user.id)
    session.add(link)
    await session.commit()
    await session.refresh(link)

    await set_cached_long_url(link.short_code, link.long_url)

    return _to_read_model(link)


@router.get("", response_model=list[LinkRead])
async def list_links(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> list[LinkRead]:
    links = (await session.scalars(select(Link).where(Link.owner_id == current_user.id))).all()
    return [_to_read_model(link) for link in links]


@router.delete("/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_link(
    link_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    link = await session.get(Link, link_id)
    if link is None or link.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")

    await session.delete(link)
    await session.commit()
    await invalidate_cached_long_url(link.short_code)
