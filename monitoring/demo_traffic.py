import random
import time
import sys
import httpx

mode = sys.argv[1]

random.seed(42)

values = {
    "buying": ["vhigh", "high", "med", "low"],
    "maint": ["vhigh", "high", "med", "low"],
    "doors": ["2", "3", "4", "5more"],
    "persons": ["2", "4", "more"],
    "lug_boot": ["small", "med", "big"],
    "safety": ["low", "med", "high"]
}

with httpx.Client(timeout=120) as client:

    if mode in ("baseline", "drift"):

        for i in range(60 if mode == "baseline" else 100):

            if mode == "baseline":
                car = {
                    key: random.choice(options)
                    for key, options in values.items()
                }

            else:
                car = {
                    "buying": "low",
                    "maint": "low",
                    "doors": "4",
                    "persons": "4",
                    "lug_boot": "big",
                    "safety": "high"
                }

            response = client.post(
                "http://localhost:8000/predict",
                json=car
            )

            print(i + 1, response.status_code)
            time.sleep(0.15)

    elif mode == "agent":

        response = client.post(
            "http://localhost:8002/agent/chat",
            json={
                "message": "The car has low buying price, low maintenance cost, 4 doors, capacity for 4 persons, big luggage boot, and high safety."
            }
        )

        print(response.status_code)
        print(response.json())