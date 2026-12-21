### Changed

- The portal follows the singular vocabulary names of the IHFC vocabularies. Eight vocabularies
  moved, and the address of each of their concepts with them: `conductivity-condition`,
  `conductivity-method`, `conductivity-source`, `exploration-method`, `geographic-environment`,
  `heat-flow-correction`, `heat-flow-probe` and `temperature-correction`. The heat-flow method
  `bootstrap` is now `bootstrapping`, labelled "Bootstrapping method". The temperature corrections
  `AAPG` and `uncorrected` are now `aapg-correction` and `not-corrected`. A migration moves every
  stored address, and the loaded vocabularies, to the new names, and reverses. An upload that
  writes `[AAPG]`, `[uncorrected]` or `[not corrected]` reads the renamed correction.
