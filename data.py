"""
Mock Scooter Data for DDoS Demo Server
Generates realistic electric scooter fleet data
"""

import random
from typing import List, Dict


# Base location (Madrid, Spain - can be changed)
BASE_LAT = 40.4168
BASE_LON = -3.7038


SCOOTER_MODELS = [
    "X500 Pro",
    "X500 Pro",
    "X500 Pro",
    "X750 Elite",
    "X750 Elite",
    "X1000 Sport",
    "Urban Commuter",
    "Urban Commuter",
    "City Glide",
    "City Glide",
    "Metro Bolt",
    "Metro Bolt",
    "Eco Rider",
    "Eco Rider",
    "Speedster V2"
]


def generate_scooters(count: int = 15) -> List[Dict]:
    """Generate a fleet of mock scooters with realistic data"""
    scooters = []

    for i in range(count):
        # Random position within ~5km of base location
        lat_offset = random.uniform(-0.045, 0.045)
        lon_offset = random.uniform(-0.045, 0.045)

        scooter = {
            "id": f"scooter-{i+1:03d}",
            "model": random.choice(SCOOTER_MODELS),
            "battery_level": random.randint(15, 100),
            "location": {
                "lat": round(BASE_LAT + lat_offset, 6),
                "lon": round(BASE_LON + lon_offset, 6)
            },
            "status": random.choice(["available", "available", "available", "rented", "maintenance"]),
            "last_seen": "2026-03-15T10:30:00Z"
        }
        scooters.append(scooter)

    return scooters


# Generate initial fleet
SCOOTER_FLEET = generate_scooters(15)


def get_scooter_by_id(scooter_id: str) -> Dict:
    """Get a specific scooter by ID"""
    for scooter in SCOOTER_FLEET:
        if scooter["id"] == scooter_id:
            return scooter.copy()
    return None


def get_available_scooters() -> List[Dict]:
    """Get all available scooters"""
    return [s.copy() for s in SCOOTER_FLEET if s["status"] == "available"]


def get_fleet_stats() -> Dict:
    """Get fleet statistics"""
    total = len(SCOOTER_FLEET)
    available = sum(1 for s in SCOOTER_FLEET if s["status"] == "available")
    rented = sum(1 for s in SCOOTER_FLEET if s["status"] == "rented")
    maintenance = sum(1 for s in SCOOTER_FLEET if s["status"] == "maintenance")

    return {
        "total": total,
        "available": available,
        "rented": rented,
        "maintenance": maintenance
    }


def update_scooter_location(scooter_id: str) -> None:
    """Simulate scooter movement (small random drift)"""
    for scooter in SCOOTER_FLEET:
        if scooter["id"] == scooter_id:
            # Small random movement
            lat_drift = random.uniform(-0.0001, 0.0001)
            lon_drift = random.uniform(-0.0001, 0.0001)
            scooter["location"]["lat"] = round(scooter["location"]["lat"] + lat_drift, 6)
            scooter["location"]["lon"] = round(scooter["location"]["lon"] + lon_drift, 6)
            break
