from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "static" / "images" / "logos"
OUT.mkdir(parents=True, exist_ok=True)

companies = [
    ("google", "Google", "#4285F4", "#34A853"),
    ("microsoft", "Microsoft", "#00A4EF", "#7FBA00"),
    ("amazon", "Amazon", "#FF9900", "#146EB4"),
    ("meta", "Meta", "#0866FF", "#00D1FF"),
    ("apple", "Apple", "#111827", "#4B5563"),
    ("netflix", "Netflix", "#E50914", "#221F1F"),
    ("tesla", "Tesla", "#E82127", "#111827"),
    ("adobe", "Adobe", "#FF0000", "#FF6B6B"),
    ("ibm", "IBM", "#0066B2", "#003C71"),
    ("intel", "Intel", "#0071C5", "#67B7FF"),
    ("infosys", "Infosys", "#007CC3", "#00B3E6"),
    ("tcs", "Tata Consultancy Services", "#FF5A3D", "#1D4ED8"),
    ("wipro", "Wipro", "#00A699", "#004D5C"),
    ("accenture", "Accenture", "#A100FF", "#111827"),
    ("capgemini", "Capgemini", "#12ABDB", "#003B5C"),
    ("oracle", "Oracle", "#F80000", "#111827"),
    ("salesforce", "Salesforce", "#00A1E0", "#005290"),
    ("paypal", "PayPal", "#003087", "#009CDE"),
    ("uber", "Uber", "#111827", "#374151"),
    ("airbnb", "Airbnb", "#FF5A5F", "#0F172A"),
]

def font_size_for(name: str) -> int:
    n = len(name)
    if n <= 7:
        return 30
    if n <= 10:
        return 26
    if n <= 16:
        return 22
    return 18

for slug, name, c1, c2 in companies:
    fs = font_size_for(name)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="320" height="120" viewBox="0 0 320 120">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{c1}" stop-opacity="0.95"/>
      <stop offset="1" stop-color="{c2}" stop-opacity="0.95"/>
    </linearGradient>
    <filter id="s" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#000" flood-opacity="0.25"/>
    </filter>
  </defs>

  <rect x="10" y="10" width="300" height="100" rx="22" fill="url(#g)" filter="url(#s)"/>
  <rect x="10" y="10" width="300" height="100" rx="22" fill="none" stroke="rgba(255,255,255,0.25)"/>

  <text x="160" y="68"
        text-anchor="middle"
        font-family="Sora, ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial"
        font-size="{fs}"
        font-weight="800"
        fill="white"
        letter-spacing="0.2">{name}</text>
</svg>
"""
    (OUT / f"{slug}.svg").write_text(svg, encoding="utf-8")

print(f"Generated {len(companies)} logos in: {OUT}")