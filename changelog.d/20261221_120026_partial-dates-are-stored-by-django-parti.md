### Changed

- Partial dates are stored by django-partial-dates as the text `1990`, `1990-06` or
  `1990-06-14`. Migrations convert an assessment's start and completion dates and a heat flow's
  date of acquisition in place, and FairDM's and django-literature's migrations convert theirs.
  A date with an unpadded month such as `1990-6` is now refused, on the assessment form and on
  an upload's row.
