# The portal does not offer discussions yet: no record page has a Discussion tab, and
# the discussion address of a record does not exist.

import re

import pytest
from django.urls import NoReverseMatch
from fairdm import plugins
from fairdm.core.dataset.models import Dataset
from fairdm.core.measurement.models import Measurement
from fairdm.core.project.models import Project
from fairdm.core.sample.models import Sample

from tests.factories import HeatFlowSiteFactory, ThermalGradientFactory


class TestDiscussions:
    @pytest.mark.parametrize("model", [Project, Dataset, Sample, Measurement])
    def test_no_record_type_registers_a_discussion(self, model):
        registered = plugins.registry.get_plugins_for_model(model)

        assert "discussion" not in [plugin.get_name() for plugin, _ in registered]

    @pytest.fixture
    def records(self, published_dataset):
        return {
            "dataset": published_dataset,
            "site": HeatFlowSiteFactory(dataset=published_dataset),
            "measurement": ThermalGradientFactory(dataset=published_dataset),
        }

    @pytest.mark.parametrize("kind", ["dataset", "site", "measurement"])
    def test_a_record_page_has_no_discussion_tab(
        self, client, records, admin_user, kind
    ):
        record = records[kind]
        client.force_login(admin_user)

        response = client.get(record.get_absolute_url())

        assert response.status_code == 200
        page = response.content.decode()
        links = re.findall(r"<a\b[^>]*>.*?</a>", page, re.S | re.I)
        assert not [link for link in links if "discussion" in link.lower()]
        with pytest.raises(NoReverseMatch):
            plugins.reverse(record, "discussion")
