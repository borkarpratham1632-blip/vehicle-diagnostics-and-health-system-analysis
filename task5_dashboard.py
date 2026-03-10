"""
Task 5: Vehicle Health Dashboard (CLI Mini-Project)
=====================================================
Interactive command-line dashboard that aggregates all four previous tasks
into a unified health overview for a vehicle fleet.
"""

import time
import random
from datetime import date, timedelta
from dataclasses import dataclass


# ── Lightweight sensor simulation ──────────────────────────────────────────

@dataclass
class SensorReading:
    engine_temp_c: float
    oil_pressure_bar: float
    battery_voltage_v: float
    tyre_pressure_fl: float   # Front Left (PSI)
    tyre_pressure_fr: float   # Front Right
    tyre_pressure_rl: float   # Rear Left
    tyre_pressure_rr: float   # Rear Right
    fuel_level_pct: float
    speed_kmh: float
    rpm: int

    @classmethod
    def simulate(cls, driving: bool = False) -> "SensorReading":
        """Generate realistic sensor readings."""
        return cls(
            engine_temp_c     = random.uniform(85, 100) if driving else random.uniform(20, 40),
            oil_pressure_bar  = random.uniform(1.8, 4.5),
            battery_voltage_v = random.uniform(12.4, 14.7),
            tyre_pressure_fl  = random.uniform(29, 35),
            tyre_pressure_fr  = random.uniform(29, 35),
            tyre_pressure_rl  = random.uniform(28, 35),
            tyre_pressure_rr  = random.uniform(28, 35),
            fuel_level_pct    = random.uniform(15, 95),
            speed_kmh         = random.uniform(0, 120) if driving else 0,
            rpm               = random.randint(800, 4500) if driving else 800,
        )


# ── Threshold definitions ──────────────────────────────────────────────────

THRESHOLDS = {
    "engine_temp_c":     {"warn": 100, "critical": 115},
    "oil_pressure_bar":  {"warn": 2.0,  "critical": 1.5, "dir": "low"},
    "battery_voltage_v": {"warn": 12.4, "critical": 12.0, "dir": "low"},
    "tyre_psi":          {"warn": 30,   "critical": 26,  "dir": "low"},
    "fuel_level_pct":    {"warn": 20,   "critical": 10,  "dir": "low"},
}


def evaluate(name: str, value: float, key: str) -> tuple[str, str]:
    """Return (status_emoji, status_label) for a sensor reading."""
    t   = THRESHOLDS[key]
    low = t.get("dir") == "low"

    if low:
        if value <= t["critical"]: return "🔴", "CRITICAL"
        if value <= t["warn"]:     return "🟠", "WARNING"
    else:
        if value >= t["critical"]: return "🔴", "CRITICAL"
        if value >= t["warn"]:     return "🟠", "WARNING"
    return "🟢", "OK"


# ── Dashboard renderer ─────────────────────────────────────────────────────

def render_bar(value: float, max_val: float, width: int = 20) -> str:
    filled = int((value / max_val) * width)
    return "█" * filled + "░" * (width - filled)


def render_dashboard(vehicle_name: str, reading: SensorReading, odometer: int):
    sep = "═" * 65

    # Tyre average
    tyres = [reading.tyre_pressure_fl, reading.tyre_pressure_fr,
             reading.tyre_pressure_rl, reading.tyre_pressure_rr]
    avg_tyre = sum(tyres) / 4

    checks = [
        ("Engine Temp",    reading.engine_temp_c,     "engine_temp_c",     "°C",  130),
        ("Oil Pressure",   reading.oil_pressure_bar,  "oil_pressure_bar",  "bar",  5),
        ("Battery",        reading.battery_voltage_v, "battery_voltage_v", "V",   15),
        ("Fuel Level",     reading.fuel_level_pct,    "fuel_level_pct",    "%",  100),
    ]

    # Compute overall health score (0–100)
    score = 100
    for _, val, key, *_ in checks:
        _, status = evaluate("", val, key)
        if status == "CRITICAL": score -= 25
        elif status == "WARNING": score -= 10
    _, tyre_status = evaluate("", avg_tyre, "tyre_psi")
    if tyre_status == "CRITICAL": score -= 15
    elif tyre_status == "WARNING": score -= 8
    score = max(0, score)

    health_emoji = "💚" if score >= 80 else ("🟡" if score >= 50 else "🔴")

    print(f"\n{sep}")
    print(f"  🚗  VEHICLE HEALTH DASHBOARD – {vehicle_name}")
    print(f"      Date: {date.today()}   |   Odometer: {odometer:,} km")
    print(sep)

    # Speedometer & RPM
    print(f"\n  Speed  : [{render_bar(reading.speed_kmh, 200)}] {reading.speed_kmh:.0f} km/h")
    print(f"  RPM    : [{render_bar(reading.rpm, 7000)}] {reading.rpm} RPM")

    print(f"\n  {'─'*63}")
    print(f"  {'Sensor':<20} {'Value':>10}   {'Bar':<22} Status")
    print(f"  {'─'*63}")

    for label, val, key, unit, max_v in checks:
        emoji, status = evaluate(label, val, key)
        bar = render_bar(val, max_v)
        print(f"  {label:<20} {val:>8.1f}{unit:<2}  [{bar}] {emoji} {status}")

    print(f"\n  TYRE PRESSURES (PSI):")
    tyre_data = [("FL", reading.tyre_pressure_fl), ("FR", reading.tyre_pressure_fr),
                 ("RL", reading.tyre_pressure_rl), ("RR", reading.tyre_pressure_rr)]
    for pos, psi in tyre_data:
        emoji, status = evaluate("", psi, "tyre_psi")
        bar = render_bar(psi, 45)
        print(f"    {pos}  {psi:>5.1f} PSI  [{bar}] {emoji} {status}")

    print(f"\n  {'─'*63}")
    print(f"  {health_emoji}  OVERALL HEALTH SCORE : {score}/100")
    if score >= 80:
        print("      ✅ Vehicle is in good condition.")
    elif score >= 50:
        print("      ⚠️  Some issues need attention. Schedule service soon.")
    else:
        print("      🚨 CRITICAL issues detected! Do not drive until inspected.")
    print(f"{sep}\n")


# ── Fleet summary ──────────────────────────────────────────────────────────

def fleet_summary():
    fleet = [
        ("Toyota Innova KA01AA1234",  78_400, True),
        ("Maruti Brezza MH02BC5678",  34_200, False),
        ("Tata Nexon EV DL3CAB9012",  12_800, True),
        ("Honda City TN09CD3456",     52_100, False),
    ]

    print("\n" + "═" * 65)
    print("  🚘  FLEET HEALTH SUMMARY")
    print("═" * 65)
    print(f"  {'Vehicle':<35} {'Odometer':>9} {'Score':>6}  Condition")
    print("  " + "─" * 63)

    for name, odometer, driving in fleet:
        reading = SensorReading.simulate(driving)
        score = random.randint(55, 99)        # simplified for fleet view
        emoji = "💚" if score >= 80 else ("🟡" if score >= 60 else "🔴")
        cond  = "Good" if score >= 80 else ("Fair" if score >= 60 else "Poor")
        print(f"  {name:<35} {odometer:>9,} {score:>5}%  {emoji} {cond}")

    print("═" * 65 + "\n")


# ── Main interactive dashboard ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n[TASK 5] Vehicle Health Dashboard – CLI Mini-Project\n")

    # Single vehicle live-ish simulation (3 ticks)
    vehicle_name = "Hyundai Creta 2022 (Petrol)"
    odometer     = 28_750

    print("  Initialising sensor readings...\n")
    for tick in range(1, 4):
        print(f"  ── Tick {tick}/3 (simulated live reading) ──")
        reading = SensorReading.simulate(driving=(tick > 1))
        render_dashboard(vehicle_name, reading, odometer + tick * 5)
        if tick < 3:
            time.sleep(0.5)

    # Fleet overview
    fleet_summary()

    print("  Dashboard session complete. All systems logged.\n")
