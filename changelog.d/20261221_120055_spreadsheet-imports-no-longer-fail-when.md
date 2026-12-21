### Fixed

- Spreadsheet imports no longer fail when every dataset on the portal is
  private. The importer looks up the dataset it should fill, and that lookup had
  started skipping private ones.
