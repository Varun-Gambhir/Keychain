from pathlib import Path
s=['<svg xmlns="http://www.w3.org/2000/svg" width="110mm" height="90mm" viewBox="0 0 110 90" font-family="sans-serif" text-anchor="middle" font-size="3"><rect width="110" height="90" fill="white"/><text x="55" y="7" font-weight="bold">U + W   /   73.6 × 41 mm   /   Display side</text><g transform="translate(18.2 15)"><rect width="73.6" height="41" rx="2.25" fill="#eef6fb" stroke="#172a44" stroke-width=".14"/>']
for x,label in [(0,'U   ESP32-H2'),(36.8,'W   CH592F')]:
 s.append(f'<g transform="translate({x} 0)"><rect width="36.8" height="41" rx="2.25" fill="none" stroke="#057568" stroke-width=".14"/><text x="18.4" y="21">{label}</text>')
 for a in [3.2,33.6]:
  for b in [3.25,31.75]:s.append(f'<circle cx="{a}" cy="{b}" r="1.5" stroke="black" stroke-width=".1" fill="white"/>')
 s.append('</g>')
s.append('<path d="M36.8 -3 V44" stroke="#cb3525" stroke-width=".18" stroke-dasharray="1 .5"/></g><text x="55" y="64" fill="#cb3525">Red line · V-score through panel center</text><text x="55" y="70" fill="#057568">Green · finished corners R2.25 after separation</text><path d="M45 76v3m0 -1.5h20m0 -1.5v3" stroke="black" stroke-width=".16"/><text x="55" y="84">20 mm check · Print at 100%</text></svg>')
Path('Corner-template.svg').write_text(''.join(s))
