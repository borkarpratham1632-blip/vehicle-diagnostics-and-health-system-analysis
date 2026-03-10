"""
Task 4: Predictive Maintenance Scheduler
=========================================
Tracks vehicle components, monitors wear indicators, and generates
a prioritised maintenance schedule with estimated costs.
"""

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Optional


@dataclass
class Component:
    name: str
    last_service_km: int
    last_service_date: date
    service_interval_km: int
    service_interval_days: int
    estimated_cost_inr: float
    current_km: int = 0
    wear_percent: float = 0.0          # 0 = new, 100 = due for replacement
    notes: str = ""

    def update_wear(self, current_km: int, current_date: date):
        """Recalculate wear percentage based on km AND days elapsed."""
        self.current_km = current_km
        km_elapsed      = current_km - self.last_service_km
        days_elapsed    = (current_date - self.last_service_date).days

        km_wear  = (km_elapsed  / self.service_interval_km)  * 100
        day_wear = (days_elapsed / self.service_interval_days) * 100
        self.wear_percent = round(min(max(km_wear, day_wear), 120), 1)  # cap at 120 %

    @property
    def km_until_service(self) -> int:
        return max(0, self.service_interval_km - (self.current_km - self.last_service_km))

    @property
    def days_until_service(self) -> int:
        due_date = self.last_service_date + timedelta(days=self.service_interval_days)
        return max(0, (due_date - date.today()).days)

    @property
    def priority(self) -> str:
        if self.wear_percent >= 100:
            return "🔴 OVERDUE"
        elif self.wear_percent >= 80:
            return "🟠 URGENT"
        elif self.wear_percent >= 60:
            return "🟡 UPCOMING"
        else:
            return "🟢 OK"


class MaintenanceScheduler:
    def __init__(self, vehicle_name: str, current_km: int, registration_date: date):
        self.vehicle_name       = vehicle_name
        self.current_km         = current_km
        self.registration_date  = registration_date
        self.components: list[Component] = []

    def add_component(self, component: Component):
        component.update_wear(self.current_km, date.today())
        self.components.append(component)

    def sorted_components(self) -> list[Component]:
        return sorted(self.components, key=lambda c: -c.wear_percent)

    def overdue_cost(self) -> float:
        return sum(c.estimated_cost_inr for c in self.components if c.wear_percent >= 100)

    def urgent_cost(self) -> float:
        return sum(c.estimated_cost_inr for c in self.components if 80 <= c.wear_percent < 100)

    def next_service_summary(self) -> dict:
        """Return the single next most-critical service item."""
        due = [c for c in self.components if c.wear_percent < 100]
        if not due:
            return {}
        next_item = min(due, key=lambda c: c.km_until_service)
        return {
            "component":  next_item.name,
            "in_km":      next_item.km_until_service,
            "in_days":    next_item.days_until_service,
            "cost":       next_item.estimated_cost_inr,
        }

    def print_report(self):
        sep = "=" * 70
        print(sep)
        print(f"  PREDICTIVE MAINTENANCE REPORT – {self.vehicle_name}")
        print(sep)
        print(f"  Current Odometer : {self.current_km:,} km")
        print(f"  Report Date      : {date.today()}")
        print(sep)

        headers = f"  {'Component':<28} {'Wear%':>6} {'Priority':<14} {'Due (km)':>9} {'Due (days)':>10} {'Cost ₹':>9}"
        print(headers)
        print("  " + "─" * 68)

        for c in self.sorted_components():
            print(f"  {c.name:<28} {c.wear_percent:>5}%  {c.priority:<14} "
                  f"{c.km_until_service:>9,} {c.days_until_service:>10,} {c.estimated_cost_inr:>9,.0f}")

        print("  " + "─" * 68)
        overdue = self.overdue_cost()
        urgent  = self.urgent_cost()
        print(f"\n  💸 Overdue items total  : ₹{overdue:>10,.0f}")
        print(f"  ⚠️  Urgent items total   : ₹{urgent:>10,.0f}")
        print(f"  📋 Estimated next spend : ₹{overdue + urgent:>10,.0f}")

        nxt = self.next_service_summary()
        if nxt:
            print(f"\n  🔧 NEXT SERVICE : {nxt['component']} in {nxt['in_km']:,} km / {nxt['in_days']} days (₹{nxt['cost']:,.0f})")

        print(sep + "\n")


# ── Run Task 4 ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n[TASK 4] Predictive Maintenance Scheduler\n")

    today       = date.today()
    scheduler   = MaintenanceScheduler("Honda City 2020 (Petrol)", 42_500, date(2020, 6, 15))

    components = [
        Component("Engine Oil & Filter",      38_000, today - timedelta(days=95),
                  5_000,  90,  1_200),
        Component("Air Filter",               30_000, today - timedelta(days=210),
                  15_000, 365, 600),
        Component("Cabin Air Filter",         28_000, today - timedelta(days=300),
                  15_000, 365, 500),
        Component("Spark Plugs",              20_000, today - timedelta(days=730),
                  30_000, 730, 2_400),
        Component("Brake Pads (Front)",       35_000, today - timedelta(days=180),
                  40_000, 730, 3_500),
        Component("Brake Fluid",              20_000, today - timedelta(days=700),
                  30_000, 730, 700),
        Component("Coolant Flush",            10_000, today - timedelta(days=900),
                  40_000, 730, 1_500),
        Component("Tyres (Rotation)",         40_000, today - timedelta(days=30),
                  10_000, 180, 400),
        Component("Timing Belt / Chain",       0,     today - timedelta(days=1460),
                  80_000, 1460, 8_000),
        Component("Transmission Fluid",       15_000, today - timedelta(days=800),
                  40_000, 1095, 1_800),
    ]

    for comp in components:
        scheduler.add_component(comp)

    scheduler.print_report()
