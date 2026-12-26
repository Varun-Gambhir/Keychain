# Enclosure3 – Kitty Keychain in Blender (based on v3.5-RevJ)

Open `Kitty_Keychain_v3.5.blend` in Blender 5.3+. Render with Cycles (F12). Three cameras are set up:
`HeroCam` (front 3/4, active), `BackCam` (back 3/4) and `EarsCam` (ear close-up).

## What's in the scene
- **Geometry:** the v3.5 CAD shells, tessellated at ~4 µm, with smooth shading and weighted normals. Nothing is remeshed, so every dimension matches the printable parts.
- **Front shell:** glossy tangerine with a clear coat.
- **Inner-ear bowls:** blush pink. It fades into the orange rim by bowl depth (vertex attribute `bowl_depth`).
- **Back cover:** glossy cream.
- **Whisker grooves:** espresso.
- **Window bezel:** charcoal.
- **Display:** black glass with a 128 × 64 pixel-art cat face glowing mint-cyan. Edit the packed image `OLED_Face` to change the expression.
- **Hardware:** a polished steel key ring through mounting hole H2 (top-right), two rose-gold chain links and a charm bead.
- **Studio:** a mint seamless backdrop, warm key light, cool rim light, top fill and warm kicker. AgX (Medium High Contrast) colour management.

## Folders
- `renders/` – final 1600 × 1200 renders: hero front, back 3/4, ear close-up.
- `meshes/` – colour-zone meshes used by the scene, plus the ear depth/mask data.
- `print/` – the printable v3.5 shells (STL). Print these; the colours above are for visualisation only.
