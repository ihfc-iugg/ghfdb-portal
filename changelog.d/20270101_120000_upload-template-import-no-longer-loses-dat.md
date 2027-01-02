### Fixed

- The upload template import refuses a row that has a coordinate or a parent value but no site
  name, instead of storing a site with no name and no location.
- A fault in a site or parent cell is reported against its own row when an earlier site has
  several rows, instead of against its place among the rows kept.
- The import stores a child's probe type, and stores probe metadata when only a probe type is
  given.
- A probe penetration, length or tilt that is not a number, or a probe type that is not in the
  vocabulary, refuses the file naming the row and column, instead of being stored as empty.
