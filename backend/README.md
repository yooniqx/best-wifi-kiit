# Best Wi-Fi API (local prototype)

Runs on Python 3.10+ with no installed packages. Without Supabase environment variables, SQLite stores readings locally. To share readings across devices, create a Supabase project, run `supabase/migrations/202612130001_measurements.sql` in its SQL Editor, then set `SUPABASE_URL` and the server-only `SUPABASE_SECRET_KEY` on the API host. A legacy `SUPABASE_SERVICE_ROLE_KEY` is also accepted. See `.env.example`. Never put a secret key in the HTML, Flutter client, chat, or GitHub.

```powershell
python backend/server.py
```

By default the API is at `http://127.0.0.1:8788`; the preview is served separately at `http://127.0.0.1:8765/`. Health reports `sqlite-local` or `supabase` as its active store. The Supabase server secret is only read by this Python API. Do not expose that key in the app or frontend.

Endpoints:

- `GET /health`
- `GET /v1/campuses` or `/v1/locations`
- `GET /v1/rankings?campus=25&structure=academic&block=C&floor=2F`
- `POST /v1/measurements` (JSON body example below)
- `GET /v1/measurements` (count only)

```json
{"campus":25,"structure":"academic","block":"C","floor":"2F","zone":"C-211","download_mbps":42.5,"upload_mbps":9.8,"rtt_ms":34,"rssi_dbm":-61,"latitude":20.3647,"longitude":85.8169,"location_accuracy_m":14,"platform":"android","consent":true}
```

Send the example with `X-Client-Id` set to a random, stable ID generated on that app installation. The service limits each ID to 10 submissions per day and one repeat per identical zone every two minutes. This discourages accidental repeats but does not establish a student's identity.

The API cannot produce a real “best” zone until readings exist. A recommendation requires three readings in the last 30 days. Its simple score is recomputed from stored readings whenever rankings are requested, so a Supabase submission appears on other devices at their next refresh. This is live aggregation, not deep learning. The API requires current GPS coordinates and <=60 m reported accuracy, checks the broad KIIT area and an approximate selected-campus pin (where available), then discards the coordinates; it retains the reported accuracy. These checks cannot prove the selected indoor block, floor, or room. Add Supabase Auth (ideally KIIT email sign-in) and zone-level QR, beacon, or access-point verification before public launch. The API stores no SSID, BSSID, GPS coordinates, or public IP; M-Lab tests themselves may disclose IP/time per M-Lab’s policy. The local server binds to localhost by default. Do not expose it publicly without HTTPS, authentication/rate limits, abuse controls, database backups and a privacy notice.

Campus 25 academic Blocks A/B/C and GF/1F/2F/3F are represented. KP-25 is a separate hostel pin from KIIT Navigator; internal blocks and floors are not verified and are deliberately not fabricated. Other campuses have verified campus-level names but await verified block/floor catalogs. Readings may be submitted for manually selected zones while a catalog is being finalized.
