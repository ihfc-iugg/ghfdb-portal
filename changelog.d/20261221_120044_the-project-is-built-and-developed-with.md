### Changed

- The project is built and developed with uv instead of Poetry, and the shared
  workflows are pinned at v0.6.0. The container image installs its dependencies
  with uv from `uv.lock`. The FairDM packages stay at the commits the previous
  lockfile held.
