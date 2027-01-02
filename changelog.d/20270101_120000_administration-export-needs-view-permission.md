### Fixed

- The export on the determination changelist in the administration interface is open only to staff who hold the view permission on determinations, the permission the changelist itself needs. Before, any staff account could download every published determination.
- The export writes the `geo_lithology` and `geo_stratigraphy` columns from the interval's lithology and geological timescale terms, separated by semicolons, instead of leaving both empty.
