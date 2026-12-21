### Changed

- FairDM moves to commit `1c2e0819`, which declares the base image and PostGIS
  version a portal runs on. django-compressor and django-libsass are no longer
  installed, so the image no longer runs `manage.py compress` on start.
