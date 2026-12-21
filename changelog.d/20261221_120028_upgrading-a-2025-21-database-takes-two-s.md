### Changed

- Upgrading a 2025.21 database takes two steps: it is migrated by the last release on FairDM
  0.2.1, then converted with `repair_references`, `upgrade_literature`,
  `upgrade_vocabularies` and `sync_vocabularies` before the current image starts
  ([upgrading from 2025.21](deploy/README.md#upgrading-a-database-from-202521)).
