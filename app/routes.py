import uuid

from fastapi import APIRouter, HTTPException
from neela_common.status import RideStatus

from .events import publish
from .store import rides

router = APIRouter(prefix="/rides")


@router.post("")
def request_ride(body: dict):
    ride = {"id": f"r-{uuid.uuid4().hex[:6]}", "rider_id": body["rider_id"], "pickup": body["pickup"],
            "dropoff": body["dropoff"], "status": RideStatus.REQUESTED, "driver_id": None}
    rides[ride["id"]] = ride
    publish("ride.requested", ride)
    return ride


@router.get("/{ride_id}")
def get_ride(ride_id: str):
    ride = rides.get(ride_id)
    if not ride:
        raise HTTPException(404)
    return ride


@router.get("")
def list_rides(status: str | None = None):
    return [r for r in rides.values() if status is None or r["status"] == status]


@router.post("/{ride_id}/assign")
def assign(ride_id: str, body: dict):
    """Called by the ops console when a dispatcher picks a driver."""
    ride = rides[ride_id]
    if ride["status"] != RideStatus.REQUESTED:
        raise HTTPException(409, "not_requested")
    ride["driver_id"] = body["driver_id"]
    ride["status"] = RideStatus.ASSIGNED
    publish("ride.assigned", ride)
    return ride


@router.post("/{ride_id}/pickup")
def pickup(ride_id: str):
    ride = rides[ride_id]
    ride["status"] = RideStatus.PICKED_UP
    publish("ride.picked-up", ride)
    return ride


@router.post("/{ride_id}/complete")
def complete(ride_id: str):
    ride = rides[ride_id]
    ride["status"] = RideStatus.COMPLETED
    publish("ride.completed", ride)
    return ride


@router.post("/{ride_id}/cancel")
def cancel(ride_id: str):
    ride = rides[ride_id]
    if ride["status"] not in (RideStatus.REQUESTED, RideStatus.ASSIGNED):
        raise HTTPException(409, "too_late")
    ride["status"] = RideStatus.CANCELLED
    publish("ride.cancelled", ride)
    return ride
