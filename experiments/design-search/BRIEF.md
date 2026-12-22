# Signal Harbor — coastal operations dashboard

Build a complete, original offline browser dashboard for a harbor operator monitoring six coastal sensor stations. Make it feel like a real, premium maritime monitoring instrument, not a generic SaaS template with interchangeable cards. Let the visual language, information hierarchy, charts, maps/diagrams, typography, icons, motion and interface states express the same coherent theme. Make the graphic quality excellent and purposeful; polish the operational experience, not just a hero image. Use original or appropriately licensed local imagery/assets, meaningful data graphics and original compositions. No external service, credentials or paid asset is needed. Do not reproduce another product's interface.

The operator must see the six stations and their status, identify alerts, filter stations, inspect a station with an intelligible trend/history, acknowledge an alert, and see the updated status and counts persist after reload. Provide keyboard-accessible controls, responsive layouts at 1440×900 and 390×844, clear hover/focus/selected states, readable contrast and no horizontal page overflow. The mobile interface should be designed, not a shrunk desktop. Use real visual feedback for operator actions. Treat sample data as synthetic.

| Station | Status | Wave height (m) | Wind (kt) |
| --- | --- | ---: | ---: |
| North Jetty | alert | 2.8 | 29 |
| East Breakwater | normal | 1.2 | 13 |
| Lighthouse Point | normal | 0.9 | 11 |
| Outer Buoy | alert | 3.4 | 35 |
| Ferry Basin | normal | 0.5 | 8 |
| South Pier | normal | 1.1 | 15 |

Provide a useful overview of the actual dataset, an accurate station status/count, and a clearly labeled trend visualization for the selected station using plausible synthetic history ending at its listed wave height. Acknowledge an alert by changing it to acknowledged (not normal); all still shows all six, alerts shows only unacknowledged alerts, and the alert count decreases. Reload must preserve acknowledgment. Do not fake an interaction or use hidden elements to satisfy checks.

Deliver `product/index.html` and any local relative assets under `product/`. It must run offline when served as static files (no npm build, server process, external fonts, APIs, CDNs or login). Keep all candidate work inside the current workspace. The delivery format is selected for this benchmark, not a universal recommendation for apps. No publication or deployment.

For the shared evaluator, add the following public hooks to the real visible controls and information (not duplicate invisible test elements). The UI wording and placement may differ:
- `data-testid="alert-count"`: numeric unacknowledged alert count (numeric text only).
- `data-testid="filter-all"`, `data-testid="filter-alert"`: native accessible filter buttons.
- `data-testid="station"`: each displayed selectable station item; also give it `data-station="North Jetty"` etc. The interactive item must expose its station name as text.
- `data-testid="station-detail"`: visible selected station panel with station name, status and current wave height. Use the words alert, acknowledged or normal for status.
- `data-testid="trend"`: the visible selected station data visualization.
- `data-testid="acknowledge"`: accessible button to acknowledge an unacknowledged selected alert.
