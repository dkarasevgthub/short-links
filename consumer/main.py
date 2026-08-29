import asyncio
import json
import logging
from datetime import datetime

from aiokafka import AIOKafkaConsumer
from sqlalchemy import select

from app.core.config import settings
from app.db.session import async_session_factory
from app.models.click_event import ClickEvent
from app.models.link import Link

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("consumer")


async def handle_event(event: dict) -> None:
    short_code = event["short_code"]

    async with async_session_factory() as session:
        link = await session.scalar(select(Link).where(Link.short_code == short_code))
        if link is None:
            logger.warning(
                "Received click for unknown short_code=%s", short_code)
            return

        click = ClickEvent(
            link_id=link.id,
            short_code=short_code,
            clicked_at=datetime.fromisoformat(event["clicked_at"]),
            ip_address=event.get("ip_address"),
            referrer=event.get("referrer"),
            user_agent=event.get("user_agent"),
        )
        session.add(click)
        await session.commit()


async def main() -> None:
    consumer = AIOKafkaConsumer(
        settings.kafka_clicks_topic,
        bootstrap_servers=settings.kafka_bootstrap_servers,
        group_id=settings.kafka_consumer_group,
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="earliest",
    )

    await consumer.start()
    logger.info("Consumer started, listening on topic=%s",
                settings.kafka_clicks_topic)
    try:
        async for message in consumer:
            try:
                await handle_event(message.value)
            except Exception:
                logger.exception(
                    "Failed to process click event: %s", message.value)
    finally:
        await consumer.stop()


if __name__ == "__main__":
    asyncio.run(main())
