### Changed

- Continuous integration now calls the shared workflows in `django-mvp/shared`
  for everything but the tests and the build checks, rather than maintaining
  its own copies. Tests run against the single
  Python 3.13 and Django 5.2 combination the portal is deployed on.
