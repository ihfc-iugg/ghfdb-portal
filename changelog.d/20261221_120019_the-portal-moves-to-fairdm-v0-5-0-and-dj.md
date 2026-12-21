### Changed

- The portal moves to FairDM v0.5.0 and django-literature 0.4, installed from PyPI, with
  fairdm-geo at the commit that moves it to FairDM's vocabularies. FairDM no longer installs django-research-vocabs, so every vocabulary
  term the portal stores is the address of a concept in a published vocabulary, held through
  django-controlled-vocabularies. The heat flow fields use the IHFC vocabularies at their
  addresses under `https://w3id.org/ihfc-iugg/vocabularies/`, and the image reads them from
  those addresses with `sync_vocabularies` each time it starts, before it scores records. A
  start whose vocabulary server does not answer keeps the terms already loaded. FairDM's
  own vocabularies are read the same way, from `https://w3id.org/fairdm/vocabularies/` with `.ttl` added.
  No vocabulary is kept in the repository. The temperature method vocabulary gains `DST` and `cDST`.
