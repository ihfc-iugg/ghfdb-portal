### Changed

- `deploy/docker-compose.yml` runs a complete portal anywhere with `docker compose up`: Traefik
  with Let's Encrypt certificates, the portal, a Celery worker and Celery beat, nginx serving
  uploaded files, PostGIS 17-3.5 and Redis 7. The release it runs is `PORTAL_VERSION`, and
  `deploy/stack.env.example` lists the variables it needs. It no longer joins an external Traefik
  network or carries a Watchtower label, so publishing a release no longer redeploys a server by
  itself.
