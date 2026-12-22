"""
Step 4 — F1 Telemetry vs Airfoil Model Comparison
---------------------------------------------------
Loads a real F1 session with FastF1, pulls the fastest lap's speed trace,
finds the real top speed, and compares it against the drag your airfoil.py
calculator predicts at that exact speed.

Run this in the same folder as airfoil.py — it imports estimate_cl,
estimate_cd, lift_drag_force and zero_lift_angle from it, which is the whole
point of this step: reusing the calculator code instead of rewriting it.

First run needs an internet connection (FastF1 downloads session data once,
then caches it locally so later runs are fast).
"""

import os
import fastf1
import numpy as np
import matplotlib.pyplot as plt

from airfoil import estimate_cl, estimate_cd, lift_drag_force, zero_lift_angle


# --- Step A: enable local caching so FastF1 doesn't re-download each run ---
# Some FastF1 versions expect this folder to already exist, so we create it
# ourselves first instead of assuming enable_cache() will do it.
HERE = os.path.dirname(os.path.abspath(__file__))  # this script's own folder, so it works from any terminal location
cache_dir = os.path.join(HERE, "f1_cache")
os.makedirs(cache_dir, exist_ok=True)
fastf1.Cache.enable_cache(cache_dir)

# --- Step B: load a real session ---
# Monza is a good first choice — it has the longest, cleanest straights on
# the calendar, so "top speed" there is a genuinely steady, low-downforce
# straight-line number, closer to what a simple 2D airfoil model can predict.
session = fastf1.get_session(2024, "Monza", "Q")
session.load()

# --- Step C: pull the fastest lap and its car telemetry ---
fastest_lap = session.laps.pick_fastest()
car_data = fastest_lap.get_car_data().add_distance()  # add_distance() adds a metres x-axis

speed_trace = car_data["Speed"]        # km/h, one sample per telemetry point
distance_trace = car_data["Distance"]  # metres into the lap

# --- Step D: find the real top speed point ---
# Simplest starting approach: the single highest-speed sample on the lap.
# Refinement for later: restrict to samples on the main straight only
# (e.g. a known distance range), since the global max can occasionally land
# right before braking rather than at a clean steady-state point.
top_speed_idx = speed_trace.idxmax()
top_speed_kmh = speed_trace[top_speed_idx]
top_speed_distance = distance_trace[top_speed_idx]

print(f"Real telemetry top speed: {top_speed_kmh:.1f} km/h "
      f"at {top_speed_distance:.0f} m into the lap")

# --- Step E: run your existing calculator at that exact speed ---
naca_code = "2412"
chosen_angle = 5  # same angle used in airfoil.py's main block — keep them matched
alpha_l0 = zero_lift_angle(naca_code)  # camber correction, from the airfoil's own shape
cl = estimate_cl(chosen_angle, alpha_l0)
cd = estimate_cd(cl)
predicted_lift, predicted_drag = lift_drag_force(cl, cd, top_speed_kmh)

print(f"\nYour model at {top_speed_kmh:.1f} km/h, {chosen_angle}° angle of attack "
      f"(zero-lift angle {alpha_l0:.2f}°):")
print(f"  Cl = {cl:.3f}, Cd = {cd:.4f}")
print(f"  Predicted Lift = {predicted_lift:.1f} N, Drag = {predicted_drag:.1f} N")

# --- Step F: plot real telemetry next to the model's drag-vs-speed curve ---
# Extend the curve a bit past the real top speed so it reaches all the way
# to your telemetry point instead of stopping short of it.
max_speed = max(320, top_speed_kmh + 20)
speeds_range = np.arange(50, max_speed, 10)
model_drags = [lift_drag_force(cl, cd, v)[1] for v in speeds_range]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))

# Left: real speed trace along the lap
ax1.plot(distance_trace, speed_trace, color="tab:blue")
ax1.axhline(top_speed_kmh, color="tab:blue", linestyle="--", alpha=0.4,
            label=f"Top speed = {top_speed_kmh:.0f} km/h")
ax1.set_xlabel("Distance into lap (m)")
ax1.set_ylabel("Speed (km/h)")
ax1.set_title("Real telemetry: speed around the lap")
ax1.legend()
ax1.grid(True, alpha=0.3)

# Right: your model's predicted drag curve, with the real top speed marked
ax2.plot(speeds_range, model_drags, color="tab:red",
          label="Model drag (NACA 2412, 5° AoA)")
ax2.scatter([top_speed_kmh], [predicted_drag], color="black", zorder=5,
            label=f"At real top speed: {predicted_drag:.0f} N")
ax2.set_xlabel("Speed (km/h)")
ax2.set_ylabel("Drag (N)")
ax2.set_title("Model: predicted drag vs speed")
ax2.legend()
ax2.grid(True, alpha=0.3)

fig.suptitle(f"NACA 2412 model vs real telemetry — "
             f"{session.event['EventName']} {session.event.year} Qualifying")
fig.tight_layout()
plt.savefig(os.path.join(HERE, "telemetry_vs_model.png"))
print("\nSaved telemetry_vs_model.png")