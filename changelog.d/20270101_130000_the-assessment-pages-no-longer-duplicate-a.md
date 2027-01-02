### Fixed

- A bibliography file for a publication the catalogue already holds is refused, naming that
  publication, instead of adding it a second time and letting it have a second assessment.
- Confirming a check report writes the file the report described. When a newer file has been
  supplied since, nothing is written and the reader returns to the upload page. A file whose header
  is refused no longer causes a server error at confirmation.
- Starting an assessment lands on the assessment's own page, which offers Supply a file, instead of
  on its dataset's page.
- An assessment that is awaiting a decision or complete no longer offers Supply a file, and its upload page
  sends the reader back to the assessment instead of storing a file whose confirmation did nothing.
