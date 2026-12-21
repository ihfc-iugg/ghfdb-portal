### Changed

- FairDM is updated to its current version, which brings django-mvp 0.28.
  Upgrading converts the permissions stored on projects, datasets, samples and
  measurements into access levels and deletes the stored permissions. That
  migration does not reverse, so take a database backup before deploying.
