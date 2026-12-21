### Changed

- The production image is built from a `Dockerfile` at the repository root on
  the FairDM base images, which include GDAL, GEOS and PROJ, instead of
  `deploy/Dockerfile` on `python:3.13-slim`. It serves on port 8000 rather than
  5000, and `deploy/docker-compose.yml` routes to 8000. `refresh_quality` now
  runs after `collectstatic`, as a start step.
