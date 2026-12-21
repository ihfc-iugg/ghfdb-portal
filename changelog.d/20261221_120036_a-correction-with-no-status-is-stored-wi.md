### Changed

- A correction with no status is stored with an empty status instead of `-`. The published
  file still reads and writes `-`, and the API gives
  `null` for the status of such a correction and still lists it
  ([importing data](docs/guides/importing-data.md),
  [records API](docs/guides/heat-flow-records-api.md)).
