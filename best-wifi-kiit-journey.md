# Best Wi-Fi at KIIT — prototype guide

## Core user journey

1. Open the page and scroll through the campus-to-zone story.
2. Choose a campus (or use the optional GPS suggestion), then choose a block; Campus 25 also has all four mapped floors.
3. Select the exact zone/room where you are currently standing and review any measured readings.
4. Optionally accept M-Lab’s public data policy and run a download/upload test.
5. The result is saved in this browser. Export readings as CSV for review. A zone remains unproven until repeated readings are available.

## Location sources reviewed

- The supplied KIIT distribution image gives regional grouping and campus-to-facility labels. KISS entries are excluded.
- [KIIT Navigator](https://digital.kiit.ac.in/map/) exposes searchable campus locations and filters for KIIT, KIMS, Hostels, Cafeteria, Sports, and Guest Houses. The prototype links back to it for places outside the C25Go floor map.
- [C25Go](https://c25map.fedkiit.com/) maps Campus 25, Blocks A/B, and Ground, First, Second, and Third floors. The prototype includes classroom and mapped-room labels from every floor.
- [Kide](https://github.com/Kide-Devs/Kide) describes an older Flutter campus guide with a 3D Google Maps map; its README does not provide structured room-level labels to add here.
- [Kampus-Navigator](https://github.com/sneha-315/Kampus-Navigator) provides a map/pathfinding app and coordinates for 25 campuses, which may help add a campus overview later but does not provide indoor Wi-Fi data.

The campus sources disagree on some facility labels (notably campuses 2, 14, and 15), so treat the numeric campus selector as the stable key and confirm the label before a public launch.

## Try it

Open [best-wifi-kiit.html](best-wifi-kiit.html). Select a location and zone, then check its readings. To contribute a real speed test, check the M-Lab policy consent and start the test. For now, results are saved in this browser only; use Export CSV to share the sample file manually. The speed test measures internet throughput and latency, not Wi-Fi signal strength.

## Limitations

- Until readings are submitted, no “best zone” is claimed; place names are not Wi-Fi data.
- M-Lab test results are public and may include your IP address and test time. KIIT campus/block/zone labels are kept locally in this prototype and are not sent to M-Lab. Review [M-Lab’s privacy policy](https://www.measurementlab.net/privacy/) before consenting.
- A speed test measures the end-to-end internet path, affected by Wi-Fi, device, ISP/backhaul, server and current load. Browser APIs do not expose Wi-Fi RSSI on typical devices; poor internet speed cannot be attributed solely to weak Wi-Fi.
- Campus suggestion requires browser location permission and an HTTPS or localhost page; opening the HTML directly as a file can block it. Nearby campus points overlap, so the app only auto-selects when GPS accuracy and distance to the next point are sufficiently clear. Otherwise it offers nearby campus choices for confirmation. Campus 26 has no point in the source coordinates. Indoor block, floor, and zone remain manual.
- Readings stay in local browser storage, so they do not yet contribute to shared student rankings or sync across devices. Clearing browser data removes them.
- Other campuses still have placeholder A-D blocks and generic zones. Campus 25 has mapped room labels across Ground, First, Second, and Third floors, but room labels alone do not show access point coverage.
- A single test is noisy. The current provisional score uses recent median download (70%) and upload (30%), scaled against 150/50 Mbps reference values. It does not yet include a reliable latency metric, Wi-Fi signal strength, crowding, or a reliability score. Do not treat it as a trained machine-learning model.
- The external measurement library/network may be blocked by ad blockers, browser restrictions, network policy, or opening the file directly. Host on HTTPS for the most reliable test experience.

## Next steps for real rankings

1. Confirm campus/block/floor/zone labels, and replace placeholder blocks/zones with verified maps for each campus.
2. Recruit a pilot group to test the same zones at different times, with consistent duration and device/network metadata. Keep RSSI and packet loss as separate fields when a native app or managed access points can provide them. [Use the CSV template](kiit-wifi-measurement-template.csv).
3. For automatic block/zone identification and actual signal strength, get KIIT IT’s AP-to-room map and telemetry, or build a native mobile app with location permission and Wi-Fi scanning support. Maps alone cannot tell which room has strongest Wi-Fi.
4. Connect a shared backend (for example, Supabase/Firebase) with consent, abuse controls, deduplication, privacy retention rules, and minimum sample thresholds. Start with rolling medians and time-of-day buckets; consider a model only after enough validated data.
5. Confirm campus/facility label conflicts and add room-level maps for more campuses.
