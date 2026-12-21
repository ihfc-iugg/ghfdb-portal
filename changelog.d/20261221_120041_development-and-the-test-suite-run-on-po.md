### Changed

- Development and the test suite run on PostgreSQL 16 with PostGIS 3.5, as
  production does, and FairDM moves to commit `c9c12314`, which requires PostGIS
  in every environment and installs GeoDjango. `docker compose up` starts
  PostGIS, Redis, the development server and a Celery worker. Running Django
  outside Docker needs the GDAL, GEOS and PROJ libraries. The test that applies
  every migration to an empty database runs again, and the migrations now apply
  to one. The tests and the build checks run from workflows kept in this
  repository, because the shared ones start no database and install no GDAL.
