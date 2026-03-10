"""
Task 1: Vehicle Diagnostic System (OBD-II Fault Code Interpreter)
=================================================================
Simulates reading OBD-II Diagnostic Trouble Codes (DTCs) from a vehicle's
ECU, interprets them, and suggests remediation steps.
"""

import random
from datetime import datetime


# OBD-II DTC database (code → description, severity, action)
DTC_DATABASE = {
    "P0100": ("Mass Air Flow Sensor Circuit Malfunction",      "HIGH",   "Replace MAF sensor; check wiring harness"),
    "P0171": ("System Too Lean (Bank 1)",                      "MEDIUM", "Inspect fuel injectors and vacuum leaks"),
    "P0300": ("Random/Multiple Cylinder Misfire Detected",     "HIGH",   "Check spark plugs, ignition coils, fuel system"),
    "P0420": ("Catalyst System Efficiency Below Threshold",    "MEDIUM", "Inspect O2 sensors; may need catalytic converter"),
    "P0442": ("Evaporative Emission Control System Leak",      "LOW",    "Check and tighten fuel cap; inspect EVAP hoses"),
    "P0505": ("Idle Control System Malfunction",               "MEDIUM", "Clean throttle body; check IAC valve"),
    "P0700": ("Transmission Control System Malfunction",       "HIGH",   "Scan TCM for sub-codes; inspect transmission fluid"),
    "C0035": ("Left Front Wheel Speed Sensor Circuit",         "HIGH",   "Replace wheel speed sensor; check ABS module"),
    "B0001": ("Driver Frontal Stage 1 Deployment Control",     "CRITICAL","Do NOT drive – have airbag system inspected immediately"),
    "U0100": ("Lost Communication With ECM/PCM",               "CRITICAL","Check CAN bus wiring; may need ECU replacement"),
}


class VehicleDiagnosticSystem:
    def __init__(self, vehicle_id: str, make: str, model: str, year: int):
        self.vehicle_id = vehicle_id
        self.make = make
        self.model = model
        self.year = year
        self.scan_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.active_codes: list[str] = []
        self.pending_codes: list[str] = []

    def scan_ecu(self, active: list[str] = None, pending: list[str] = None):
        """Simulate ECU scan – accepts code lists or generates random ones."""
        if active is None:
            all_codes = list(DTC_DATABASE.keys())
            self.active_codes = random.sample(all_codes, k=random.randint(1, 3))
        else:
            self.active_codes = active

        if pending is None:
            remaining = [c for c in DTC_DATABASE if c not in self.active_codes]
            self.pending_codes = random.sample(remaining, k=random.randint(0, 2))
        else:
            self.pending_codes = pending

    def interpret_code(self, code: str) -> dict:
        """Return full interpretation of a single DTC."""
        prefix_map = {"P": "Powertrain", "C": "Chassis", "B": "Body", "U": "Network/Communication"}
        if code in DTC_DATABASE:
            desc, severity, action = DTC_DATABASE[code]
        else:
            desc, severity, action = ("Unknown code", "UNKNOWN", "Consult manufacturer service manual")

        return {
            "code":     code,
            "system":   prefix_map.get(code[0], "Unknown"),
            "description": desc,
            "severity": severity,
            "action":   action,
        }

    def overall_severity(self) -> str:
        """Determine worst-case severity across all active codes."""
        priority = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"]
        worst = "LOW"
        for code in self.active_codes:
            sev = self.interpret_code(code)["severity"]
            if priority.index(sev) < priority.index(worst):
                worst = sev
        return worst

    def generate_report(self):
        """Print a formatted diagnostic report."""
        sep = "=" * 60
        print(sep)
        print("       VEHICLE DIAGNOSTIC REPORT")
        print(sep)
        print(f"  Vehicle   : {self.year} {self.make} {self.model}")
        print(f"  VIN / ID  : {self.vehicle_id}")
        print(f"  Scan Time : {self.scan_time}")
        print(sep)

        print(f"\n  ACTIVE FAULT CODES ({len(self.active_codes)} found):\n")
        for code in self.active_codes:
            info = self.interpret_code(code)
            print(f"  ┌─ [{info['severity']}] {info['code']} – {info['system']}")
            print(f"  │  Description : {info['description']}")
            print(f"  └─ Action      : {info['action']}\n")

        if self.pending_codes:
            print(f"  PENDING CODES ({len(self.pending_codes)} found):\n")
            for code in self.pending_codes:
                info = self.interpret_code(code)
                print(f"  ⚠  {info['code']} – {info['description']}")

        print(f"\n  OVERALL VEHICLE STATUS : {self.overall_severity()}")
        driveable = self.overall_severity() not in ["CRITICAL", "HIGH"]
        print(f"  SAFE TO DRIVE          : {'YES' if driveable else 'NO – Seek immediate service'}")
        print(sep + "\n")


# ── Run Task 1 ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n[TASK 1] Vehicle Diagnostic System\n")

    # Demo with known codes
    car = VehicleDiagnosticSystem("VH-2024-KA01", "Toyota", "Camry", 2021)
    car.scan_ecu(active=["P0300", "P0420"], pending=["P0442"])
    car.generate_report()

    # Demo with randomly generated codes
    car2 = VehicleDiagnosticSystem("VH-2024-MH02", "Honda", "Civic", 2019)
    car2.scan_ecu()
    car2.generate_report()
