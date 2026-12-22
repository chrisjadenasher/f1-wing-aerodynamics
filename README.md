# F1 Wing Aerodynamics: Python, FreeCAD and Telemetry

A small engineering project that models an F1-style wing section, builds it in CAD, and checks the model against real data.

1. **Python calculator** (`airfoil.py`): turns a NACA 4-digit code into a wing shape and predicts lift and drag.
2. **FreeCAD model** (`naca_airfoil_macro.FCMacro`): builds the same airfoil as a 3D solid, using the calculator's own coordinates.
3. **Real F1 telemetry** (`telemetry_vs_model.py`): reads the fastest lap of 2024 Monza qualifying with [FastF1](https://github.com/theOehrly/Fast-F1) and runs the model at the real top speed.
4. **XFOIL check** (`compare_to_xfoil.py`): compares the model's lift and drag with published XFOIL predictions for the NACA 2412.

## Main result

My first model used `Cl = 2*pi*alpha`, which assumes a symmetric airfoil. Against XFOIL it under-predicted lift by about 30% at 5 degrees, because the NACA 2412 has 2% camber.

I added `zero_lift_angle()`, which computes the zero-lift angle from the airfoil's own camber line (-2.08 degrees for the 2412; XFOIL gives about -2.25). With that correction the model's lift coefficient is within 7% of XFOIL from 0 to 10 degrees.

| Angle (deg) | XFOIL Cl | Model, no camber | Model, with camber | Error with camber |
| --- | --- | --- | --- | --- |
| 0 | 0.2442 | 0.0000 | 0.2278 | -6.7% |
| 2 | 0.4549 | 0.2193 | 0.4471 | -1.7% |
| 4 | 0.7153 | 0.4386 | 0.6664 | -6.8% |
| 6 | 0.9016 | 0.6580 | 0.8858 | -1.8% |
| 8 | 1.0885 | 0.8773 | 1.1051 | +1.5% |
| 10 | 1.2696 | 1.0966 | 1.3244 | +4.3% |
| 12 | 1.4114 | 1.3159 | 1.5437 | +9.4% |
| 14 | 1.5228 | 1.5353 | 1.7631 | +15.8% |

![Model vs XFOIL](images/model_vs_xfoil.png)

At the 347 km/h top speed of the fastest Monza 2024 qualifying lap, the corrected model gives about 4416 N of lift and 462 N of drag for a 1 m^2 wing at 5 degrees.

![Speed trace](images/telemetry_speed_trace_monza_2024.png)
![Model drag](images/model_drag_at_top_speed.png)

## The CAD model

![Top view](images/freecad_top_view.png)
![3D view](images/freecad_3d_view.png)

The macro draws the NACA 2412 with a 200 mm chord and extrudes it 300 mm. Seen from the front or side it is a plain rectangle, so the airfoil profile shows in the **Top** view.

## Setup

Requires Python 3.9 or newer.

```bash
pip install numpy matplotlib pandas fastf1
```

## How to run

Run everything from this folder.

```bash
python airfoil.py            # prints zero-lift angles and forces, saves plots next to the script
python compare_to_xfoil.py   # model vs XFOIL table and plot
python telemetry_vs_model.py # needs internet on the first run (FastF1 downloads and caches data)
```

The plots you generate are saved in this folder. The copies in `images/` are the ones used in this README.

### FreeCAD macro

1. Open `naca_airfoil_macro.FCMacro` in a text editor.
2. Change `PROJECT_FOLDER` near the top to the full path of this folder, so FreeCAD can import `airfoil.py`.
3. In FreeCAD, go to Macro > Macros..., add the folder containing the macro, select it and click Execute.
4. Switch to the **Top** view (press `2`) to see the airfoil profile.

## Files

| File | Purpose |
| --- | --- |
| `airfoil.py` | NACA 4-digit shape, zero-lift angle, Cl, Cd, lift and drag forces |
| `compare_to_xfoil.py` | Compares the model with XFOIL data |
| `telemetry_vs_model.py` | Loads Monza 2024 qualifying and runs the model at the top speed |
| `naca_airfoil_macro.FCMacro` | FreeCAD macro that builds the 3D wing segment |
| `naca2412_airfoil.FCStd` | The finished FreeCAD model: open it directly to see the wing without running the macro |
| `images/` | Plots and screenshots |

## Physics used

- Lift and drag: `L = 0.5 * rho * v^2 * A * Cl`, `D = 0.5 * rho * v^2 * A * Cd`, with rho = 1.225 kg/m^3.
- Thin airfoil theory: `Cl = 2*pi*(alpha - alpha_L0)`, angles in radians.
- Induced drag: `Cd = Cd0 + Cl^2 / (pi * AR * e)` with Cd0 = 0.006, AR = 3, e = 0.85.
- NACA 4-digit shape: the standard thickness polynomial added to a piecewise-parabolic camber line.

## Limitations

- Lift is a straight line with angle, so there is no stall. Trust it below about 10 degrees.
- It is one constant-chord wing, with no taper, twist, extra elements or ground effect.
- Aspect ratio, efficiency, profile drag, wing area and the 5 degree angle are assumptions.
- Telemetry measures speed, not aerodynamic force, so the F1 comparison checks trends, not magnitudes.
- The XFOIL reference is a computer prediction, not a wind-tunnel measurement.

## Data sources

- XFOIL polar for NACA 2412 at Re = 1,000,000 (Ncrit 9): [airfoiltools.com](http://airfoiltools.com/polar/details?polar=xf-naca2412-il-1000000)
- Telemetry: [FastF1](https://github.com/theOehrly/Fast-F1), 2024 Italian Grand Prix qualifying
