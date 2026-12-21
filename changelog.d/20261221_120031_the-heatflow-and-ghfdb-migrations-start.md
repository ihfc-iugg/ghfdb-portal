### Changed

- The `heat_flow` and `ghfdb` migrations start again from the schema 2025.21 left. Each app
  keeps the migrations 2025.21 applied, and new ones take that schema to the current models
  (`heat_flow` 0004 and 0005, `ghfdb` 0003). A database upgraded from 2025.21 has its heat
  flow records, samples and measurements removed before migrating, and they are uploaded again
  with the current import. Accounts, projects, datasets, reviews and literature are kept
  ([upgrading from 2025.21](deploy/README.md#upgrading-a-database-from-202521)). A development
  database built on an earlier unreleased migration has to be recreated.
