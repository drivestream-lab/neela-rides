TOPIC = "rides"


def publish(event: str, ride: dict) -> None:
    """Publish a ride event (ride.requested, ride.assigned, ride.picked-up, ride.completed, ride.cancelled)."""
    from .bus import bus
    bus.send(TOPIC, {"type": event, "ride_id": ride["id"], "status": ride["status"], "driver_id": ride.get("driver_id")})
