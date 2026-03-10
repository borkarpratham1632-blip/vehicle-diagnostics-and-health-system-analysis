"""
main.py – Automobile Engineering Technical Assessment
=====================================================
Runs all five assessment tasks sequentially and produces
a consolidated summary at the end.
"""

import sys
import time

BANNER = """
╔══════════════════════════════════════════════════════════════╗
║        AUTOMOBILE ENGINEERING – PYTHON ASSESSMENT           ║
║        Track  : Automobile Engineering → Python             ║
╚══════════════════════════════════════════════════════════════╝
"""

def run_task(title: str, module_func):
    sep = "\n" + "▓" * 65
    print(sep)
    print(f"  ▶  {title}")
    print("▓" * 65)
    try:
        module_func()
        print(f"  ✅  {title} – COMPLETED")
    except Exception as exc:
        print(f"  ❌  {title} – ERROR: {exc}")
        raise
    time.sleep(0.3)


def main():
    print(BANNER)

    # ── Import task modules ────────────────────────────────────────────────
    from task1_diagnostics     import VehicleDiagnosticSystem
    from task2_fuel_efficiency import FuelEfficiencyCalculator
    from task3_engine_performance import EnginePerformanceAnalyser
    from task4_maintenance     import MaintenanceScheduler, Component
    from task5_dashboard       import SensorReading, render_dashboard, fleet_summary
    from datetime import date, timedelta

    # ── Task 1 ─────────────────────────────────────────────────────────────
    def task1():
        car = VehicleDiagnosticSystem("VH-2024-KA01", "Toyota", "Camry", 2021)
        car.scan_ecu(active=["P0300", "P0420"], pending=["P0442"])
        car.generate_report()

    # ── Task 2 ─────────────────────────────────────────────────────────────
    def task2():
        for name, fuel, distance, consumed in [
            ("Maruti Swift (Petrol)",  "petrol", 120.0, 8.5),
            ("Tata Nexon EV",          "ev",     180.0, 27.0),
        ]:
            FuelEfficiencyCalculator(name, fuel).print_trip_report(distance, consumed)

    # ── Task 3 ─────────────────────────────────────────────────────────────
    def task3():
        EnginePerformanceAnalyser(
            "Maruti K10C (1.0L Petrol)", 998,
            90, 3500, 49, 5500
        ).print_report()

    # ── Task 4 ─────────────────────────────────────────────────────────────
    def task4():
        today     = date.today()
        scheduler = MaintenanceScheduler("Honda City 2020", 42_500, date(2020, 6, 15))
        for comp in [
            Component("Engine Oil & Filter", 38_000, today - timedelta(days=95),  5_000,  90, 1_200),
            Component("Air Filter",          30_000, today - timedelta(days=210), 15_000, 365, 600),
            Component("Spark Plugs",         20_000, today - timedelta(days=730), 30_000, 730, 2_400),
            Component("Brake Pads (Front)",  35_000, today - timedelta(days=180), 40_000, 730, 3_500),
            Component("Timing Belt",              0, today - timedelta(days=1460),80_000,1460, 8_000),
        ]:
            scheduler.add_component(comp)
        scheduler.print_report()

    # ── Task 5 ─────────────────────────────────────────────────────────────
    def task5():
        reading = SensorReading.simulate(driving=True)
        render_dashboard("Hyundai Creta 2022 (Petrol)", reading, 28_750)
        fleet_summary()

    # ── Execute all ────────────────────────────────────────────────────────
    tasks = [
        ("Task 1 – Vehicle Diagnostic System",        task1),
        ("Task 2 – Fuel Efficiency & Emissions",      task2),
        ("Task 3 – Engine Performance Analyser",      task3),
        ("Task 4 – Predictive Maintenance Scheduler", task4),
        ("Task 5 – Vehicle Health Dashboard",         task5),
    ]

    results = []
    for title, func in tasks:
        try:
            run_task(title, func)
            results.append((title, True))
        except Exception:
            results.append((title, False))

    # ── Final summary ──────────────────────────────────────────────────────
    print("\n" + "═" * 65)
    print("  ASSESSMENT SUMMARY")
    print("═" * 65)
    for title, ok in results:
        status = "✅ PASS" if ok else "❌ FAIL"
        print(f"  {status}  {title}")
    passed = sum(1 for _, ok in results if ok)
    print(f"\n  Score : {passed}/{len(results)} tasks completed successfully")
    print("═" * 65 + "\n")


if __name__ == "__main__":
    main()
