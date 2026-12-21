### Changed

- The portal moves to Django 6.0 and FairDM v0.2.1. FairDM no longer depends on django-select2,
  django-autocomplete-light or django-addanother, and chooses records with django-tomselect, so
  the last two leave the lockfile. django-mvp moves to 0.31, and django-mvp-accounts,
  django-mvp-charts, django-mvp-compliance and django-mvp-forms move to their newer releases.
  fairdm-geo moves to the commit that declares its depth interval constraint as Django 6.0
  requires.
  The publication and assessor fields on the assessment form use Tom Select in place of
  Select2, which FairDM no longer installs. FairDM's development accounts are now at
  `example.com`, so `seed_demo_data` shares `regular.user@example.com` with them.
