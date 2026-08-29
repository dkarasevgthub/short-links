import json
from datetime import datetime, timezone

from aiokafka import AIOKafkaProducer

from app.core.config import settings

_producer: AIOKafkaProducer | None = None


async def start_producer() -> None:
    global _producer
    _producer = AIOKafkaProducer(
        bootstrap_servers=settings.kafka_bootstrap_servers,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        key_serializer=lambda k: k.encode("utf-8"),
    )
    await _producer.start()


async def stop_producer() -> None:
    if _producer is not None:
        await _producer.stop()


async def publish_click_event(
    short_code: str,
    ip_address: str | None,
    referrer: str | None,
    user_agent: str | None,
) -> None:
    if _producer is None:
        return

    event = {
        "short_code": short_code,
        "clicked_at": datetime.now(timezone.utc).isoformat(),
        "ip_address": ip_address,
        "referrer": referrer,
        "user_agent": user_agent,
    }
    await _producer.send(settings.kafka_clicks_topic, value=event, key=short_code)
