# Best Wi-Fi at KIIT

A prototype to help students find and compare network performance across KIIT campus zones.

## Current prototype

- Choose a campus and block; Campus 25 includes mapped room labels on Ground, First, Second, and Third floors.
- Optionally suggest a campus using browser location. GPS points cover Campuses 1–25; indoor block, floor, and zone selection remains manual.
- Run a browser-based download/upload speed test through Measurement Lab (M-Lab).
- Save readings in this browser and export them as CSV.
- Rank zones with local readings using a provisional score based on recent median download (70%) and upload (30%). A zone needs at least three recent readings to be called the proven best.

## Run locally

The browser location feature requires localhost or HTTPS. From PowerShell, run:

```powershell
python -m http.server 8765 --directory .
```

Then open <http://localhost:8765/best-wifi-kiit.html> and allow location access when prompted.

## Data and privacy

- No Wi-Fi measurements are fabricated. A location with no readings remains unranked.
- Measurements currently stay in this browser; there is no shared backend or cross-device crowdsource database.
- The M-Lab test requires user consent. M-Lab publishes measurement data, which may include the public IP address and test time. Review [M-Lab's privacy policy](https://www.measurementlab.net/privacy/) before testing.
- Campus/block/zone selection is saved locally with readings and is not sent to M-Lab by this prototype.

## Known limitations

- A speed test measures end-to-end internet performance, not Wi-Fi signal strength (RSSI), access point coverage, or crowding.
- Browser location can suggest a campus only; it cannot reliably identify indoor block/floor/zone. Campus points are approximate pins, not building boundaries.
- Campus 26 has no GPS point in the coordinate source. Other campuses use placeholder blocks and zones; confirm and replace these before relying on rankings.
- The score is a simple provisional rule, not machine learning. Reliability and crowding are not yet included.
- Results are local to the device until a shared backend is added.

## Next steps

1. Verify block, floor, and zone labels for each campus.
2. Collect repeated speed readings across zones and times; use the included CSV template for pilot data.
3. Obtain access point locations/telemetry or build a native Wi-Fi scanner to collect signal strength and roaming information.
4. Add a shared database with privacy controls, data validation, abuse prevention, and minimum-sample ranking rules.
5. Evaluate a machine-learning model only after enough validated, repeated measurements are available.

## Files

- `best-wifi-kiit.html` — standalone prototype.
- `best-wifi-kiit-journey.md` — user journey, sources, limitations, and implementation notes.
- `kiit-wifi-measurement-template.csv` — measurement template.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
