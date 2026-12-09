"""Changes to the record plugins FairDM's add-ons register.

FairDM imports each installed app's ``plugins`` module at startup, in the order of
``INSTALLED_APPS``. The portal's apps come before the add-ons, so this module runs
first.
"""

from fairdm import plugins
from fairdm.core.dataset.models import Dataset
from fairdm.core.measurement.models import Measurement
from fairdm.core.project.models import Project
from fairdm.core.sample.models import Sample
from fairdm_discussions.plugins import Discussion

# The portal offers no discussions until fairdm-discussions works with
# django-comments-xtd 3, which breaks it. The add-on stays installed, so stored comments
# keep their tables. FairDM has no way to unregister a plugin, so the Discussion page is
# taken back out of each record type's plugins. Delete this module to restore it.
for model in (Project, Dataset, Sample, Measurement):
    registered = plugins.registry.get_plugins_for_model(model)
    registered[:] = [entry for entry in registered if entry[0] is not Discussion]
