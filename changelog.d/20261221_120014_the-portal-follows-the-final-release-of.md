### Changed

- The portal follows the final release of the IHFC vocabularies, which name every concept in one
  style: lowercase words joined by hyphens, acronyms in capitals, and `p` and `T` in their usual
  case. A well log is `well-log`, `LOGeq` is `log-equilibrium`, `insitu_probe` is
  `in-situ-probe`, `onshore_marine` is `onshore-lake-river` and `BirchClark1940` is
  `T-birch-clark-1940`. The quality scheme, the demo data, the correction statuses and the
  documentation use the new identifiers. `outrigger-ewing` now names the probe without a corer, and
  the former `outrigger_ewing` is `outrigger-ewing-corer`. A migration rewrites every stored
  address and correction status to the new identifier, and reverses. An upload that still writes
  the template's own tokens, such as `[LOGeq]`, reads the same terms as before.
