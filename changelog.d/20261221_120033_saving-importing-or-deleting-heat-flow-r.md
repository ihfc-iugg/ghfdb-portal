### Changed

- Saving, importing or deleting heat flow records recalculates their quality scores with the same
  number of reads for many records as for one. The interval, site, probe metadata, vocabulary
  terms and corrections each score reads are fetched with the records, where each record had
  fetched its own. `refresh_quality` shares the same reads.
