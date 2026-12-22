
from fastapi import FastAPI
from fastapi.responses import Response
from prometheus_client import Gauge, generate_latest
import random

app = FastAPI(title="AI Coffee Monitor")

# Prometheus Metrics
water_temperature = Gauge(
    "coffee_water_temperature",
    "Coffee machine water temperature"
)

coffee_stock = Gauge(
    "coffee_stock_percent",
    "Coffee bean stock percentage"
)

machine_online = Gauge(
    "coffee_machine_online",
    "Coffee machine online status"
)

# 咖啡機初始資料
coffee_machine = {
    "machine_id": "A01",
    "temperature": 85,
    "stock": 70,
    "online": True
}

def update_metrics():
    water_temperature.set(coffee_machine["temperature"])
    coffee_stock.set(coffee_machine["stock"])
    machine_online.set(
        1 if coffee_machine["online"] else 0
    )

@app.get("/")
def home():
    return {"message": "AI Coffee Monitor is running!"}

@app.get("/status")
def get_status():
    update_metrics()
    return coffee_machine

# 模擬正常運作
@app.get("/simulate")
def simulate():
    coffee_machine["temperature"] = random.randint(82, 90)

    coffee_machine["stock"] = max(
        0,
        coffee_machine["stock"] - random.randint(1, 3)
    )

    coffee_machine["online"] = True

    update_metrics()

    return {
        "message": "Coffee machine simulation completed",
        "status": coffee_machine
    }

# 模擬設備異常
@app.get("/simulate/fault")
def simulate_fault():
    coffee_machine["temperature"] = 105
    coffee_machine["stock"] = 5
    coffee_machine["online"] = True

    update_metrics()

    return {
        "message": "WARNING: Machine fault simulated",
        "status": coffee_machine
    }

# 恢復正常
@app.get("/reset")
def reset():
    coffee_machine["temperature"] = 85
    coffee_machine["stock"] = 70
    coffee_machine["online"] = True

    update_metrics()

    return {
        "message": "Machine reset successfully",
        "status": coffee_machine
    }

# Prometheus 讀取監控數據
@app.get("/metrics")
def metrics():
    update_metrics()

    return Response(
        generate_latest(),
        media_type="text/plain"
    )
