# Rotated U and W · longer openEMS run

Both runs reached the −50 dB energy stopping criterion with the iteration cap raised to 110,000. The RF design still misses the −10 dB matching target across BLE. See verification.txt for direct comparisons with the previous rotated sweeps, comparison.png and comparison.csv for all three layouts, and stability.csv for sensitivity to trace length.

Both XML files include the 20 × 30 × 5 mm conducting battery envelope from the previous simulation. The KiCad assemblies remain unchanged. As before, Rev U's 3D display uses the older battery. The 1.2 mm board, 0.20 mm mesh, approximate enclosure and ideal matching elements are unchanged. This checks time convergence only. Unused copper primitive warnings remain. The model does not validate radiation efficiency or hardware performance.

The rotated U comparison uses 35 Ω, W uses 50 Ω. Raw S11 uses 50 Ω. Original and straight values are archived. Previous rotated results are in original/U/previous.csv and original/W/previous.csv.

From this directory run shasum -a 256 -c inputs.sha256 to verify inputs. Use the parent project instructions for reproducing the simulation in a separate copy. Run verify.py with the same Python environment after both sweeps.
