"""
Airfoil Lift/Drag Calculator
----------------------------
This script does four things:
1. Generates the shape (x, y coordinates) of a NACA 4-digit airfoil
2. Works out the airfoil's zero-lift angle from its camber line
3. Estimates lift and drag coefficients (Cl, Cd) at different angles of attack
   using thin airfoil theory
4. Calculates real lift/drag FORCE at F1-relevant speeds, and plots everything

Every section is commented so this also works as a Python walkthrough.
"""

# --- Imports -----------------------------------------------------------
# numpy handles arrays and math, matplotlib handles plotting.
# "as np" / "as plt" just means we can type np.something instead of numpy.something
import numpy as np
import matplotlib.pyplot as plt


# --- Part 1: Generate a NACA 4-digit airfoil shape ----------------------
def naca4_coordinates(code="2412", num_points=100):
    """
    Takes a NACA 4-digit code (like '2412') and returns x, y coordinates
    describing the airfoil's upper and lower surface.

    The 4 digits mean:
      1st digit  -> max camber (as % of chord)
      2nd digit  -> location of max camber (in tenths of chord)
      3rd+4th    -> max thickness (as % of chord)
    """
    # Turn the code string into actual numbers
    m = int(code[0]) / 100.0       # max camber
    p = int(code[1]) / 10.0        # location of max camber
    t = int(code[2:4]) / 100.0     # max thickness

    # x positions along the chord, from 0 (leading edge) to 1 (trailing edge)
    x = np.linspace(0, 1, num_points)

    # Thickness distribution formula (standard NACA equation)
    yt = 5 * t * (0.2969 * np.sqrt(x) - 0.1260 * x - 0.3516 * x**2
                  + 0.2843 * x**3 - 0.1015 * x**4)

    # Camber line: different formula before vs after point of max camber (p)
    yc = np.where(
        x < p,
        m / p**2 * (2 * p * x - x**2) if p != 0 else np.zeros_like(x),
        m / (1 - p)**2 * ((1 - 2 * p) + 2 * p * x - x**2) if p != 0 else np.zeros_like(x)
    )

    # Combine thickness + camber to get upper and lower surface coordinates
    upper_x, upper_y = x, yc + yt
    lower_x, lower_y = x, yc - yt

    return upper_x, upper_y, lower_x, lower_y


# --- Part 2: Zero-lift angle from the camber line ------------------------
def zero_lift_angle(code="2412", num_points=2000):
    """
    Returns the zero-lift angle alpha_L0 in DEGREES for a NACA 4-digit airfoil.

    A cambered airfoil still makes lift at 0 degrees angle of attack. You have
    to tilt it nose-down by alpha_L0 (a negative number) before the lift
    reaches zero. Thin airfoil theory gives it as an integral over the camber
    line's slope:

        alpha_L0 = -(1/pi) * integral from 0 to pi of
                   (dyc/dx) * (cos(theta) - 1) d(theta),   x = (1 - cos(theta)) / 2

    A symmetric airfoil (no camber) gives exactly 0.
    """
    m = int(code[0]) / 100.0       # max camber
    p = int(code[1]) / 10.0        # location of max camber
    if m == 0 or p == 0:
        return 0.0

    theta = np.linspace(0, np.pi, num_points)
    x = (1 - np.cos(theta)) / 2    # chord position for each theta

    # Slope of the camber line, from differentiating the camber formulas above
    slope = np.where(
        x < p,
        2 * m / p**2 * (p - x),
        2 * m / (1 - p)**2 * (p - x)
    )

    # Trapezoid-rule integration
    f = slope * (np.cos(theta) - 1)
    integral = np.sum((f[1:] + f[:-1]) / 2 * np.diff(theta))
    return float(np.degrees(-integral / np.pi))


# --- Part 3: Estimate Cl and Cd using thin airfoil theory ---------------
def estimate_cl(alpha_deg, alpha_l0_deg=0.0):
    """
    Thin airfoil theory says Cl = 2 * pi * (alpha - alpha_L0), with the angles
    in RADIANS, for small angles.

    alpha_l0_deg is the zero-lift angle. Leave it at 0 for a symmetric airfoil.
    For a cambered airfoil like the NACA 2412, pass zero_lift_angle("2412"),
    otherwise the model under-predicts lift.
    """
    alpha_rad = np.radians(alpha_deg - alpha_l0_deg)   # degrees -> radians
    return 2 * np.pi * alpha_rad


def estimate_cd(cl, cd0=0.006, aspect_ratio=3.0, efficiency=0.85):
    """
    Rough drag estimate: a small constant "profile drag" (cd0) plus
    "induced drag" that grows with the square of Cl (this is the classic
    finite-wing drag model — real F1 wings are short/finite, not infinite 2D).
    """
    induced_drag = (cl ** 2) / (np.pi * aspect_ratio * efficiency)
    return cd0 + induced_drag


# --- Part 4: Convert Cl/Cd into real forces at given speeds -------------
def lift_drag_force(cl, cd, speed_kmh, wing_area=1.0, air_density=1.225):
    """
    Standard lift/drag equations:
        Lift = 0.5 * air_density * v^2 * wing_area * Cl
        Drag = 0.5 * air_density * v^2 * wing_area * Cd
    Speed must be in m/s for the physics to work, so we convert from km/h first.
    """
    speed_ms = speed_kmh / 3.6  # km/h -> m/s
    lift = 0.5 * air_density * speed_ms**2 * wing_area * cl
    drag = 0.5 * air_density * speed_ms**2 * wing_area * cd
    return lift, drag


# --- Run the calculator ---------------------------------------------------
if __name__ == "__main__":

    # 1. Generate and plot the airfoil shape
    naca_code = "2412"  # change this one line to try a different airfoil
    ux, uy, lx, ly = naca4_coordinates(naca_code)

    plt.figure(figsize=(8, 3))
    plt.plot(ux, uy, label="Upper surface")
    plt.plot(lx, ly, label="Lower surface")
    plt.title(f"NACA {naca_code} Airfoil Shape")
    plt.xlabel("x / chord")
    plt.ylabel("y / chord")
    plt.axis("equal")
    plt.legend()
    plt.grid(True)
    plt.savefig("airfoil_shape.png")
    print("Saved airfoil_shape.png")

    # 2. Work out the zero-lift angle for this airfoil's camber
    alpha_l0 = zero_lift_angle(naca_code)
    print(f"Zero-lift angle for NACA {naca_code}: {alpha_l0:.2f} degrees")

    # 3. Calculate Cl and Cd across a range of angles of attack
    angles = np.arange(0, 15, 1)          # 0 to 14 degrees, step 1
    cls = [estimate_cl(a, alpha_l0) for a in angles]
    cls_no_camber = [estimate_cl(a) for a in angles]
    cds = [estimate_cd(cl) for cl in cls]

    plt.figure(figsize=(6, 4))
    plt.plot(angles, cls, marker="o", label="With camber correction")
    plt.plot(angles, cls_no_camber, marker="s", linestyle="--",
             label="Without (symmetric-airfoil formula)")
    plt.title(f"Lift Coefficient vs Angle of Attack (NACA {naca_code})")
    plt.xlabel("Angle of attack (degrees)")
    plt.ylabel("Cl (lift coefficient)")
    plt.legend()
    plt.grid(True)
    plt.savefig("cl_vs_alpha.png")
    print("Saved cl_vs_alpha.png")

    # 4. Calculate real lift/drag force at F1-relevant speeds, at a chosen angle
    chosen_angle = 5  # degrees — pick something realistic for a wing
    cl = estimate_cl(chosen_angle, alpha_l0)
    cd = estimate_cd(cl)

    speeds = np.arange(50, 320, 10)  # 50 to 310 km/h, step 10
    lifts = []
    drags = []
    for v in speeds:
        L, D = lift_drag_force(cl, cd, v)
        lifts.append(L)
        drags.append(D)

    plt.figure(figsize=(6, 4))
    plt.plot(speeds, lifts, label="Lift (N)")
    plt.plot(speeds, drags, label="Drag (N)")
    plt.title(f"Lift & Drag vs Speed (angle = {chosen_angle}°)")
    plt.xlabel("Speed (km/h)")
    plt.ylabel("Force (N)")
    plt.legend()
    plt.grid(True)
    plt.savefig("force_vs_speed.png")
    print("Saved force_vs_speed.png")

    # Print a few example numbers so you can sanity-check the results
    print(f"\nAt {chosen_angle}° angle of attack: Cl = {cl:.3f}, Cd = {cd:.4f}")
    for v in [100, 200, 300]:
        L, D = lift_drag_force(cl, cd, v)
        print(f"At {v} km/h -> Lift = {L:.1f} N, Drag = {D:.1f} N")
