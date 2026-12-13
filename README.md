# Best Wi-Fi at KIIT

Student crowdsourcing prototype to compare real internet performance across campus zones. The project contains the responsive web preview, a Python API that uses Supabase when configured (SQLite fallback for local development), and a Flutter Android/Windows app shell.

## Run locally

```powershell
python backend/server.py
python -m http.server 8765
```

Open <http://127.0.0.1:8765/best-wifi-kiit.html>. API health is at <http://127.0.0.1:8788/health>. API docs and request examples: [backend/README.md](backend/README.md). To share live rankings between devices, create a Supabase project, apply the SQL migration, configure the API host with its project URL and server-only secret key, and host the API on HTTPS. This wiring is ready, but the preview currently reports `sqlite-local` until Supabase credentials are configured on the API host; readings are not cross-device before that step.

## Current real speed measurement

The browser test uses M-Lab NDT7 for download and upload. It requires internet access and explicit M-Lab data-policy consent. M-Lab may publish the tester's IP address and test time. A separate opt-in sends the measured speeds and selected campus/block/floor/zone to the Best Wi-Fi backend. A current location permission is mandatory for starting a test; the prototype checks the selected campus vicinity and broad KIIT bounds, then discards precise coordinates. It does not verify an indoor block/floor/room. The backend does not store SSID, BSSID, GPS coordinates or IP. Browser tests do not reliably expose Wi-Fi RSSI; Android native RSSI collection is a later app task.

## App source

Flutter app sources are in [app](app). Flutter, Android tooling and Windows desktop support are needed to generate platform runners and build APK/Windows release folders. Read [app/README.md](app/README.md). This workspace currently has not produced signed APKs or a Windows installer.

## Location data and limits

- KIIT campus labels are included with KISS excluded; many campus block/floor maps are not publicly verified. Generic block labels in the web preview are marked as placeholders and should not be treated as confirmed buildings.
- C25Go includes Campus 25 academic Blocks A, B, C and Ground/First/Second/Third floor labels. The prototype now includes Block C labels visible in its search. [C25Go](https://c25map.fedkiit.com/)
- KIIT Navigator shows KP-25 as a hostel pin, but its internal block/floor/zone structure is not established. [KIIT Navigator](https://digital.kiit.ac.in/map/)
- Local starter API uses SQLite and binds only to localhost. It is not production-ready: public hosting needs HTTPS, managed database, authentication or abuse controls, rate limits, backups, retention policy and a privacy notice.
- No readings are fabricated. No location has a real best result until students submit enough readings. Three recent tests is the provisional minimum. The ranking is a simple robust-median score, not machine learning. Speed tests measure end-to-end network conditions and cannot isolate Wi-Fi range, crowding or provider backhaul.
- The M-Lab measurement flow depends on M-Lab availability, device/browser support, network conditions and test server selection. No speed test can be guaranteed to work perfectly on every network/device.

## Files

- `best-wifi-kiit.html` - responsive web preview and M-Lab measurement flow.
- `backend/server.py` - local crowdsourcing API.
- `app/` - Flutter wrapper source for Android and Windows.
- `best-wifi-kiit-journey.md` - original journey and research notes.
- `kiit-wifi-measurement-template.csv` - CSV template for existing pilot readings.

MIT license; see [LICENSE](LICENSE).
