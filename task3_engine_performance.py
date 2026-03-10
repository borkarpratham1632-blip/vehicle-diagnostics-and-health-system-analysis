"""
Task 3: Engine Performance Analyser – Torque & Power Curves
============================================================
Models engine torque and power across the RPM range using a
polynomial approximation, then identifies peak performance points.
"""

import math


class EnginePerformanceAnalyser:
    """
    Simulates torque (Nm) and power (kW / BHP) curves for an engine
    using a parametric bell-curve model.

    Parameters
    ----------
    name         : engine / vehicle label
    displacement : engine displacement in cc
    max_torque   : peak torque in Nm
    torque_rpm   : RPM at which peak torque occurs
    max_power_kw : peak power in kW
    power_rpm    : RPM at which peak power occurs
    idle_rpm     : idle speed
    redline_rpm  : redline / rev limiter
    """

    def __init__(self, name: str, displacement: int,
                 max_torque: float, torque_rpm: int,
                 max_power_kw: float, power_rpm: int,
                 idle_rpm: int = 800, redline_rpm: int = 6500):
        self.name          = name
        self.displacement  = displacement
        self.max_torque    = max_torque
        self.torque_rpm    = torque_rpm
        self.max_power_kw  = max_power_kw
        self.power_rpm     = power_rpm
        self.idle_rpm      = idle_rpm
        self.redline_rpm   = redline_rpm

    # ── Physics helpers ────────────────────────────────────────────────────

    def torque_at(self, rpm: int) -> float:
        """Gaussian bell-curve torque model (Nm)."""
        sigma = (self.redline_rpm - self.idle_rpm) / 4
        t = self.max_torque * math.exp(-((rpm - self.torque_rpm) ** 2) / (2 * sigma ** 2))
        return round(max(t, 0), 2)

    def power_at_kw(self, rpm: int) -> float:
        """Power derived from torque: P = T × ω  (kW)."""
        torque = self.torque_at(rpm)
        omega  = (2 * math.pi * rpm) / 60          # rad/s
        power  = (torque * omega) / 1000            # Watts → kW
        return round(power, 2)

    def power_at_bhp(self, rpm: int) -> float:
        return round(self.power_at_kw(rpm) * 1.341, 2)

    def bmep(self, torque_nm: float) -> float:
        """Brake Mean Effective Pressure (kPa) = T * 4π / V_d."""
        v_d = self.displacement * 1e-6              # cc → m³
        return round((torque_nm * 4 * math.pi) / v_d / 1000, 2)

    # ── Curve generation ───────────────────────────────────────────────────

    def generate_curve(self, step: int = 500) -> list[dict]:
        """Return list of {rpm, torque, power_kw, power_bhp} dicts."""
        points = []
        for rpm in range(self.idle_rpm, self.redline_rpm + step, step):
            torque = self.torque_at(rpm)
            points.append({
                "rpm":       rpm,
                "torque_nm": torque,
                "power_kw":  self.power_at_kw(rpm),
                "power_bhp": self.power_at_bhp(rpm),
                "bmep_kpa":  self.bmep(torque),
            })
        return points

    def find_peaks(self, curve: list[dict]) -> dict:
        peak_torque = max(curve, key=lambda x: x["torque_nm"])
        peak_power  = max(curve, key=lambda x: x["power_kw"])
        return {"peak_torque": peak_torque, "peak_power": peak_power}

    def efficiency_band(self, curve: list[dict], threshold: float = 0.85) -> tuple[int, int]:
        """RPM range where torque >= threshold × peak torque."""
        peak_t = max(p["torque_nm"] for p in curve)
        band   = [p["rpm"] for p in curve if p["torque_nm"] >= threshold * peak_t]
        return (min(band), max(band)) if band else (0, 0)

    # ── ASCII chart ────────────────────────────────────────────────────────

    def ascii_chart(self, curve: list[dict], width: int = 40):
        max_t = max(p["torque_nm"] for p in curve)
        max_p = max(p["power_kw"]  for p in curve)
        print(f"\n  RPM    | Torque (Nm) {'':5} | Power (kW)")
        print(f"  {'─'*7}+{'─'*22}+{'─'*22}")
        for p in curve:
            t_bar = int((p["torque_nm"] / max_t) * width)
            pw_bar = int((p["power_kw"]  / max_p) * width)
            print(f"  {p['rpm']:5d}  | {'█'*t_bar:<{width}} | {'░'*pw_bar}")

    # ── Report ─────────────────────────────────────────────────────────────

    def print_report(self):
        sep = "=" * 60
        curve = self.generate_curve()
        peaks = self.find_peaks(curve)
        band  = self.efficiency_band(curve)

        print(sep)
        print(f"  ENGINE PERFORMANCE REPORT – {self.name}")
        print(sep)
        print(f"  Displacement   : {self.displacement} cc")
        print(f"  Idle / Redline : {self.idle_rpm} / {self.redline_rpm} RPM")
        print(f"\n  PEAK TORQUE : {peaks['peak_torque']['torque_nm']} Nm @ {peaks['peak_torque']['rpm']} RPM")
        print(f"  PEAK POWER  : {peaks['peak_power']['power_kw']} kW ({peaks['peak_power']['power_bhp']} BHP) @ {peaks['peak_power']['rpm']} RPM")
        print(f"  POWER BAND  : {band[0]}–{band[1]} RPM  (≥85 % torque threshold)")

        print("\n  TORQUE / POWER CURVE (ASCII):")
        self.ascii_chart(curve)

        print(f"\n  DETAILED TABLE (every 500 RPM):")
        print(f"  {'RPM':>6} | {'Torque (Nm)':>12} | {'Power (kW)':>10} | {'Power (BHP)':>11} | {'BMEP (kPa)':>10}")
        print(f"  {'─'*6}-+-{'─'*12}-+-{'─'*10}-+-{'─'*11}-+-{'─'*10}")
        for p in curve:
            print(f"  {p['rpm']:>6} | {p['torque_nm']:>12} | {p['power_kw']:>10} | {p['power_bhp']:>11} | {p['bmep_kpa']:>10}")
        print(sep + "\n")


# ── Run Task 3 ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n[TASK 3] Engine Performance Analyser\n")

    engines = [
        EnginePerformanceAnalyser("Maruti K10C (1.0L Petrol)", 998,
                                  90, 3500, 49, 5500, 800, 6000),
        EnginePerformanceAnalyser("Toyota 1GD-FTV (2.8L Diesel)", 2755,
                                  450, 1600, 130, 3400, 700, 3800),
    ]

    for engine in engines:
        engine.print_report()
