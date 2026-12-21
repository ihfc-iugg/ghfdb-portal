### Changed

- Each correction flag takes only the statuses of its own collection in the `heat-flow-correction`
  vocabulary, on the model, in the edit form and in an upload. The in-situ flag takes
  `considered-p`, `considered-T`, `considered-pT` and `not-considered`. The temperature flag takes
  `corrected`, `drift-corrected`, `tilt-corrected` and `uncorrected`, so a tilt-corrected
  temperature can now be recorded. Each of the seven effects takes `present-corrected`,
  `present-uncorrected`, `present-insignificant` and `unrecognized`. A status stored under another
  flag is no longer accepted, and an upload cell that does not fit its flag stores no status, as an
  unmatched cell did before. The shorthand `Yes` means `present-corrected` and is read only on the
  seven effects.
