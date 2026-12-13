create table if not exists public.measurements (
  id uuid primary key,
  created_at timestamptz not null default now(),
  campus integer not null check (campus between 1 and 26),
  structure text not null check (structure in ('academic','kp-25')),
  block text not null default '',
  floor text not null default '',
  zone text not null check (char_length(zone) between 1 and 120),
  download_mbps double precision not null check (download_mbps between 0 and 100000),
  upload_mbps double precision not null check (upload_mbps between 0 and 100000),
  rtt_ms double precision check (rtt_ms between 0 and 60000),
  rssi_dbm integer check (rssi_dbm between -120 and 0),
  platform text not null default 'unknown',
  consent boolean not null check (consent),
  client_id text not null,
  location_accuracy_m double precision not null check (location_accuracy_m between 0 and 60)
);

create index if not exists measurements_zone_time_idx
  on public.measurements (campus, structure, block, floor, created_at desc);

alter table public.measurements enable row level security;
-- No anonymous policies. The API server alone uses the service-role key.
-- Never place the service-role key in the Flutter app or browser page.
