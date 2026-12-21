### Changed

- Development and CI run on PostgreSQL 17 with PostGIS 3.5, the version FairDM
  `1c2e0819` declares. Production still runs 16 until its database is upgraded.
  A local database created on 16 has to be dumped and restored, or recreated,
  to start on 17.
