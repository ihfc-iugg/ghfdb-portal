### Changed

- FairDM moves to commit `b89656ae`, where a sample holds its own location as a
  WGS 84 point and the shared `Point` table is removed. A site is the
  only record that holds coordinates; intervals and measurements are listed at
  their site's coordinates, shown only to someone who may see that site. A
  site's form takes a latitude and a longitude, and its `elevation` stays the
  only elevation. The published `lat_NS` and `long_EW` values do not change.
