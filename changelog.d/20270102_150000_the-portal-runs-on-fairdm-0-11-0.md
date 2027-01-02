### Changed

- The portal runs on FairDM 0.11.0, which brings django-mvp 0.52, django-mvp-tables 0.4 and
  django-literature 0.6. **Before deploying**, set `NUM_PROXIES` and the `EMAIL_*` variables in
  the server's `stack.env`: FairDM now refuses to start in production without them. The deployment
  guide lists them.
- Reference lookups give the services they ask the portal's own address as a contact.

### Fixed

- The API keeps giving quantities as plain numbers with their unit named in `units`, and its
  schema builds again, under FairDM's new quantity field.
- The GHFDB parent table's window listing a parent's children opens again.
- The site, depth interval and conductivity tables show their site's latitude and longitude again.
- An assessment's page shows its state and, to its uploader, the Correct and Supply a file
  buttons again, and the Depth intervals, Corrections and children cards show their counts again.
