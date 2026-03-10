"""
Task 2: Fuel Efficiency & Emissions Calculator
===============================================
Calculates real-world fuel efficiency metrics and estimates CO₂ / NOₓ
emissions based on driving data. Supports petrol, diesel, CNG, and EV.
"""

# Emission factors (kg of CO2 per litre / per kWh)
EMISSION_FACTORS = {
    "petrol":  2.31,   # kg CO2 / litre
    "diesel":  2.68,   # kg CO2 / litre
    "cng":     1.89,   # kg CO2 / kg
    "ev":      0.082,  # kg CO2 / kWh (India grid average)
}

# Approximate cost per unit (INR)
FUEL_COST = {
    "petrol": 105.0,   # ₹/litre
    "diesel":  93.0,   # ₹/litre
    "cng":     90.0,   # ₹/kg
    "ev":       8.5,   # ₹/kWh
}


class FuelEfficiencyCalculator:
    def __init__(self, vehicle_name: str, fuel_type: str):
        self.vehicle_name = vehicle_name
        self.fuel_type = fuel_type.lower()
        if self.fuel_type not in EMISSION_FACTORS:
            raise ValueError(f"Unsupported fuel type: {fuel_type}. Choose from {list(EMISSION_FACTORS)}")

    # ── Core calculations ──────────────────────────────────────────────────

    def fuel_efficiency(self, distance_km: float, fuel_used: float) -> float:
        """Return km per litre (or km per kWh for EV)."""
        if fuel_used <= 0:
            raise ValueError("Fuel used must be positive.")
        return round(distance_km / fuel_used, 2)

    def co2_emissions(self, fuel_used: float) -> float:
        """Return CO2 emitted in kg."""
        return round(EMISSION_FACTORS[self.fuel_type] * fuel_used, 3)

    def trip_cost(self, fuel_used: float) -> float:
        """Return trip cost in INR."""
        return round(FUEL_COST[self.fuel_type] * fuel_used, 2)

    def annual_projection(self, daily_distance_km: float, efficiency: float,
                          working_days: int = 300) -> dict:
        """Project annual fuel use, emissions, and cost."""
        annual_km      = daily_distance_km * working_days
        annual_fuel    = annual_km / efficiency
        annual_co2_kg  = self.co2_emissions(annual_fuel)
        annual_cost    = self.trip_cost(annual_fuel)
        trees_needed   = round(annual_co2_kg / 21, 1)   # ~21 kg CO2 absorbed / tree / year
        return {
            "annual_km":       round(annual_km, 1),
            "annual_fuel":     round(annual_fuel, 2),
            "annual_co2_kg":   annual_co2_kg,
            "annual_cost_inr": annual_cost,
            "trees_to_offset": trees_needed,
        }

    def compare_with_ev(self, fuel_used: float, distance_km: float) -> dict:
        """Compare current fuel vehicle vs equivalent EV trip."""
        current_co2   = self.co2_emissions(fuel_used)
        current_cost  = self.trip_cost(fuel_used)

        # EV equivalent (assume 6.5 km/kWh average efficiency)
        ev_kwh        = distance_km / 6.5
        ev_co2        = round(EMISSION_FACTORS["ev"] * ev_kwh, 3)
        ev_cost       = round(FUEL_COST["ev"] * ev_kwh, 2)

        return {
            "current_co2_kg":  current_co2,
            "ev_co2_kg":       ev_co2,
            "co2_saved_kg":    round(current_co2 - ev_co2, 3),
            "current_cost_inr": current_cost,
            "ev_cost_inr":     ev_cost,
            "cost_saved_inr":  round(current_cost - ev_cost, 2),
        }

    # ── Report ─────────────────────────────────────────────────────────────

    def print_trip_report(self, distance_km: float, fuel_used: float):
        sep = "-" * 55
        eff   = self.fuel_efficiency(distance_km, fuel_used)
        co2   = self.co2_emissions(fuel_used)
        cost  = self.trip_cost(fuel_used)
        proj  = self.annual_projection(distance_km / 10, eff)   # assume 1/10 trip as daily
        ev    = self.compare_with_ev(fuel_used, distance_km)

        unit = "kWh" if self.fuel_type == "ev" else ("kg" if self.fuel_type == "cng" else "L")

        print(sep)
        print(f"  FUEL EFFICIENCY REPORT – {self.vehicle_name}")
        print(sep)
        print(f"  Fuel Type      : {self.fuel_type.upper()}")
        print(f"  Distance       : {distance_km} km")
        print(f"  Fuel Used      : {fuel_used} {unit}")
        print(f"  Efficiency     : {eff} km/{unit}")
        print(f"  CO₂ Emitted    : {co2} kg")
        print(f"  Trip Cost      : ₹{cost}")
        print(sep)
        print("  ANNUAL PROJECTION (est.):")
        print(f"    Total km     : {proj['annual_km']} km")
        print(f"    Fuel Used    : {proj['annual_fuel']} {unit}")
        print(f"    CO₂ Output   : {proj['annual_co2_kg']} kg")
        print(f"    Total Cost   : ₹{proj['annual_cost_inr']}")
        print(f"    Trees Needed : {proj['trees_to_offset']} trees to offset")

        if self.fuel_type != "ev":
            print(sep)
            print("  EV COMPARISON (same trip):")
            print(f"    EV CO₂       : {ev['ev_co2_kg']} kg  (saved {ev['co2_saved_kg']} kg)")
            print(f"    EV Cost      : ₹{ev['ev_cost_inr']}  (saved ₹{ev['cost_saved_inr']})")
        print(sep + "\n")


# ── Run Task 2 ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\n[TASK 2] Fuel Efficiency & Emissions Calculator\n")

    vehicles = [
        ("Maruti Swift (Petrol)",  "petrol", 120.0, 8.5),
        ("Tata Nexon (Diesel)",    "diesel", 200.0, 12.0),
        ("Tata Nexon EV",          "ev",     180.0, 27.0),
    ]

    for name, fuel, distance, consumed in vehicles:
        calc = FuelEfficiencyCalculator(name, fuel)
        calc.print_trip_report(distance, consumed)
