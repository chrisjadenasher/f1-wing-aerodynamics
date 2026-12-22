"""
Step 6 — Compare airfoil.py against published NACA 2412 data
-------------------------------------------------------------
Reference data: XFOIL prediction polar for NACA 2412, Re = 1,000,000,
Ncrit = 9, Mach 0 (airfoiltools.com, file xf-naca2412-il-1000000).
Values below are copied directly from that polar at selected angles.

What this script checks:
  1. Cl vs angle of attack: the plain thin-airfoil model vs XFOIL
  2. Same again, with the camber correction (zero-lift angle) added. The
     zero-lift angle is computed from the airfoil's camber line.
  3. Drag: your model's profile drag (cd0) and total drag vs XFOIL's
     2D airfoil drag

Run in the same folder as airfoil.py.
"""

import numpy as np
import matplotlib.pyplot as plt

from airfoil import estimate_cl, estimate_cd, zero_lift_angle

# --- Reference data: XFOIL, NACA 2412, Re = 1e6 ---------------------------
# columns: alpha (deg), Cl, Cd
XFOIL = np.array([
    [-2.0, 0.0272, 0.00653],
    [ 0.0, 0.2442, 0.00568],
    [ 2.0, 0.4549, 0.00581],
    [ 4.0, 0.7153, 0.00711],
    [ 6.0, 0.9016, 0.00945],
    [ 8.0, 1.0885, 0.01270],
    [10.0, 1.2696, 0.01591],
    [12.0, 1.4114, 0.02015],
    [14.0, 1.5228, 0.02622],
])
alpha = XFOIL[:, 0]
cl_ref = XFOIL[:, 1]
cd_ref = XFOIL[:, 2]

# Zero-lift angle of NACA 2412.
#   From thin airfoil theory, computed from the camber line in airfoil.py:
ALPHA_L0 = zero_lift_angle("2412")
#   From the XFOIL polar above (Cl crosses zero near alpha = -2.25 degrees):
ALPHA_L0_XFOIL = -2.25
print(f"Zero-lift angle: theory {ALPHA_L0:.2f} deg, XFOIL {ALPHA_L0_XFOIL:.2f} deg\n")

# --- Your model's predictions ---------------------------------------------
cl_model = np.array([estimate_cl(a) for a in alpha])

# Camber-corrected thin airfoil theory: Cl = 2*pi*(alpha - alpha_L0).
# A cambered airfoil makes lift at 0 degrees, so the whole line shifts left.
cl_model_cambered = np.array([estimate_cl(a, ALPHA_L0) for a in alpha])

# Drag: cd0 on its own is the 2D profile drag (comparable to XFOIL).
# estimate_cd() adds induced drag for a finite wing (AR = 3), which a 2D
# wind-tunnel / XFOIL polar does not include. It is evaluated at the
# camber-corrected Cl, the model's best estimate of lift.
cd_profile_only = np.full_like(alpha, 0.006)
cd_model_total = np.array([estimate_cd(cl) for cl in cl_model_cambered])

# --- Print a comparison table ---------------------------------------------
print(f"{'alpha':>6} | {'Cl XFOIL':>8} {'Cl model':>8} {'err %':>7} "
      f"| {'Cl +camber':>10} {'err %':>7}")
print("-" * 62)
for a, r, m, mc in zip(alpha, cl_ref, cl_model, cl_model_cambered):
    err = 100 * (m - r) / r if abs(r) > 0.05 else float("nan")
    err_c = 100 * (mc - r) / r if abs(r) > 0.05 else float("nan")
    print(f"{a:6.1f} | {r:8.4f} {m:8.4f} {err:7.1f} | {mc:10.4f} {err_c:7.1f}")

print("\nDrag at 4 degrees:")
i = list(alpha).index(4.0)
print(f"  XFOIL 2D Cd           = {cd_ref[i]:.5f}")
print(f"  Model profile cd0     = {cd_profile_only[i]:.5f}")
print(f"  Model total Cd (3D)   = {cd_model_total[i]:.5f}  (includes induced drag)")

# --- Plots ---------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))

ax1.plot(alpha, cl_ref, "ko-", label="XFOIL (Re = 1e6)")
ax1.plot(alpha, cl_model, "r--s", label="Model: Cl = 2*pi*alpha")
ax1.plot(alpha, cl_model_cambered, "g--^",
         label=f"Model + camber (alpha_L0 = {ALPHA_L0:.2f} deg)")
ax1.set_xlabel("Angle of attack (deg)")
ax1.set_ylabel("Cl")
ax1.set_title("Lift coefficient: model vs XFOIL, NACA 2412")
ax1.grid(True, alpha=0.3)
ax1.legend()

ax2.plot(alpha, cd_ref, "ko-", label="XFOIL 2D Cd")
ax2.plot(alpha, cd_profile_only, "r--", label="Model profile drag (cd0 = 0.006)")
ax2.plot(alpha, cd_model_total, "b--s", label="Model total Cd (cd0 + induced, AR = 3)")
ax2.set_xlabel("Angle of attack (deg)")
ax2.set_ylabel("Cd")
ax2.set_title("Drag coefficient: model vs XFOIL")
ax2.grid(True, alpha=0.3)
ax2.legend()

fig.tight_layout()
plt.savefig("model_vs_xfoil.png", dpi=150)
print("\nSaved model_vs_xfoil.png")
