### Fixed

- The IHFC vocabularies are read from one fixed revision of the controlled vocabularies
  repository instead of from the published site. The site renamed seven thermal conductivity
  vocabularies and changed the exploration, temperature method and source concepts the portal's
  records, quality scheme and upload templates still use, so `sync_vocabularies` failed to load
  seven of them and the tests failed on every run. The portal reads the revision it was built
  against until it is moved to the renamed concepts.
