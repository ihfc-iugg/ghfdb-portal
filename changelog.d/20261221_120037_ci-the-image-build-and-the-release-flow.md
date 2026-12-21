### Changed

- CI, the image build and the release flow call the reusable workflows in
  `FAIR-DM/shared` v0.1.0. The tests, the browser tests and the code quality
  checks run in the FairDM development image against the PostGIS version the
  pinned FairDM declares. The required checks are now `call-tests / Tests`,
  `call-browser-tests / Browser tests`, `call-build / Code Quality`,
  `call-build / Security Scan` and `call-image / Build image`. The package
  build check is gone: the portal ships as an image, not a package.
