### Added

- `manage.py repair_references` rewrites the stored DOI, ISSN and ISBN of every reference that
  django-literature 0.3 would refuse to convert: a DOI written as an address, an ISSN that lost
  its leading zeros, an ISSN and an ISBN in each other's field, and several of one in one field.
  Each reference keeps its first ISSN and first ISBN, and every other value is written into its
  note. It prints each change, and `--dry-run` writes nothing.
