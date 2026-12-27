# Shared pytest fixtures for the test_ghfdb test suite.

from pathlib import Path

import openpyxl
import pytest
from fairdm.factories import DatasetFactory
from heat_flow import vocabularies
from heat_flow.vocabularies import GEOGRAPHIC_ENVIRONMENT, concepts, term

from project.ghfdb.models import GHFDBParent
from tests.factories import HeatFlowSiteFactory, ParentHeatFlowFactory


@pytest.fixture
def dataset(db):
    return DatasetFactory()


@pytest.fixture
def public_dataset(db):
    # DatasetFactory defaults to Visibility.PRIVATE, which an anonymous API
    # request never sees, and a public dataset shows its samples and
    # measurements only once it is published. The API tests need a dataset an
    # anonymous consumer can actually read, so this is separate from `dataset`
    # above rather than changing what that fixture builds (FS-007).
    from fairdm.utils.choices import Visibility

    return DatasetFactory(visibility=Visibility.PUBLIC, published=True)


@pytest.fixture
def official_upload_template_workbook():
    # The official GHFDB upload template, opened unmodified (FS-009 US-3).
    path = (
        Path(__file__).resolve().parents[1]
        / "fixtures"
        / "official_upload_template.xlsx"
    )
    return openpyxl.load_workbook(path, data_only=True)


@pytest.fixture
def heat_flow_chain(dataset):
    # Complete GHFDB record chain required by all GHFDB tests. Returns the child
    # ``HeatFlow`` instance; related objects are accessible via its FK/reverse-FK
    # relations.
    from heat_flow.models import (
        HeatFlow,
        HeatFlowCorrection,
        HeatFlowInterval,
        HeatFlowSite,
        IntervalConductivity,
        ParentHeatFlow,
        ProbeMetadata,
        ThermalGradient,
    )

    site = HeatFlowSite.objects.create(
        dataset=dataset,
        name="Test Site",
        country="Germany",
        continent="Europe",
        environment_id=term(GEOGRAPHIC_ENVIRONMENT, "onshore-continental"),
    )

    interval = HeatFlowInterval.objects.create(
        dataset=dataset,
        site=site,
        name="Test Interval",
        top=0,
        bottom=500,
    )

    ProbeMetadata.objects.create(
        interval=interval,
        penetration=3.5,
    )

    gradient = ThermalGradient.objects.create(
        dataset=dataset,
        sample=interval,
        name="Test Gradient",
        value=25.0,
    )

    conductivity = IntervalConductivity.objects.create(
        dataset=dataset,
        sample=interval,
        name="Test Conductivity",
        value=2.5,
    )

    parent = ParentHeatFlow.objects.create(
        dataset=dataset,
        sample=site,
        name="Test Parent",
        value=70.0,
        ghfdb_id=1,
    )

    child = HeatFlow.objects.create(
        dataset=dataset,
        sample=interval,
        name="Test Child",
        value=70.0,
        parent=parent,
        thermal_gradient=gradient,
        thermal_conductivity=conductivity,
        ghfdb_id=1,
    )

    # Create all 9 HeatFlowCorrection instances
    for correction_type, _ in HeatFlowCorrection.CorrectionTypeChoices.choices:
        HeatFlowCorrection.objects.create(
            heat_flow=child,
            correction_type=correction_type,
            status="",
        )

    return child


@pytest.fixture
def sample_ghfdb_row():
    # Minimal valid dict of GHFDB flat-column values for import testing. Column names
    # match the official GHFDB spreadsheet headers.
    return {
        "ID": "1",
        "ID_parent": "1",
        "name": "test_site",
        "lat_NS": "48.0",
        "long_EW": "11.0",
        "elevation": "",
        "Country": "Germany",
        "Region": "",
        "Continent": "Europe",
        "Domain": "",
        # The concept's identifier. Its label is "Onshore (continental)".
        "environment": "onshore-continental",
        "explo_method": "",
        "explo_purpose": "",
        "total_depth_MD": "",
        "total_depth_TVD": "",
        "q": "70.0",
        "q_uncertainty": "5.0",
        "q_top": "0",
        "q_bottom": "500",
        "q_method": "",
        "q_date": "",
        "T_grad_mean": "25.0",
        "T_grad_uncertainty": "",
        "T_grad_mean_cor": "",
        "T_grad_uncertainty_cor": "",
        "T_method_top": "",
        "T_method_bottom": "",
        "T_shutin_top": "",
        "T_shutin_bottom": "",
        "T_corr_top": "",
        "T_corr_bottom": "",
        "T_number": "",
        "T_top_mean": "",
        "T_top_uncertainty": "",
        "T_bot_mean": "",
        "T_bot_uncertainty": "",
        "tc_mean": "2.5",
        "tc_uncertainty": "",
        "tc_source": "",
        "tc_location": "",
        "tc_method": "",
        "tc_saturation": "",
        "tc_pT_conditions": "",
        "tc_pT_function": "",
        "tc_number": "",
        "tc_strategy": "",
        "probe_penetration": "",
        "probe_type": "",
        "probe_length": "",
        "probe_tilt": "",
        "Surface_temperature": "",
        "corr_HP_flag": "No",
        "corr_IS_flag": "",
        "corr_T_flag": "",
        "corr_S_flag": "",
        "corr_E_flag": "",
        "corr_TOPO_flag": "",
        "corr_PAL_flag": "",
        "corr_SUR_flag": "",
        "corr_CONV_flag": "",
        "corr_HR_flag": "",
        "geo_lithology": "",
        "geo_stratigraphy": "",
        "c_comment": "",
        "p_comment": "",
        "Reviewer_name": "Test Reviewer",
        "publication_reference": "test_ref_2024",
    }


# Distinct from ``heat_flow_chain`` above, which the pre-existing test suite still
# depends on and which this run leaves alone. Named per FS-006, and built by
# direct ORM calls, per ``tests/README.md``.


def build_site_and_parent(dataset, *, name="Test Site", published=True, ghfdb_id=1):
    """Create a ``HeatFlowSite`` and its ``ParentHeatFlow``.

    Returns the parent; the site is reachable as ``parent.sample``. Shared by
    every fixture below, so the published, unpublished and multi-site
    variants build the same graph rather than each repeating it.
    """
    from heat_flow.models import HeatFlowSite, ParentHeatFlow

    site = HeatFlowSite.objects.create(
        dataset=dataset,
        name=name,
        country="Germany",
        continent="Europe",
        environment_id=term(GEOGRAPHIC_ENVIRONMENT, "onshore-continental"),
    )
    return ParentHeatFlow.objects.create(
        dataset=dataset,
        sample=site,
        name=f"{name} Parent",
        value=70.0,
        ghfdb_id=ghfdb_id if published else None,
    )


def build_child(
    dataset,
    parent,
    *,
    name="Test Child",
    published=True,
    include_gradient=True,
    include_conductivity=True,
    include_probe_metadata=True,
    missing_correction=None,
    is_relevant=False,
    ghfdb_id=1,
):
    """Create one child ``HeatFlow`` under *parent*, with its interval, its
    sub-measurements and all nine corrections.

    Each keyword omits exactly the one piece it names, so the partial-chain
    fixtures reuse this builder rather than each writing their own graph.
    """
    from heat_flow.models import (
        HeatFlow,
        HeatFlowCorrection,
        HeatFlowInterval,
        IntervalConductivity,
        ProbeMetadata,
        ThermalGradient,
    )
    from heat_flow.signals import Recalculation

    # Every save below asks for the scores to be recalculated, and the nine corrections
    # would each recalculate the child and its parent again. Deferred, they are
    # recalculated once, when the child is complete.
    with Recalculation.deferred():
        interval = HeatFlowInterval.objects.create(
            dataset=dataset,
            site=parent.sample,
            name=f"{name} Interval",
            top=0,
            bottom=500,
        )

        if include_probe_metadata:
            ProbeMetadata.objects.create(interval=interval, penetration=3.5)

        gradient = None
        if include_gradient:
            gradient = ThermalGradient.objects.create(
                dataset=dataset,
                sample=interval,
                name=f"{name} Gradient",
                value=25.0,
            )

        conductivity = None
        if include_conductivity:
            conductivity = IntervalConductivity.objects.create(
                dataset=dataset,
                sample=interval,
                name=f"{name} Conductivity",
                value=2.5,
            )

        child = HeatFlow.objects.create(
            dataset=dataset,
            sample=interval,
            name=name,
            value=70.0,
            parent=parent,
            thermal_gradient=gradient,
            thermal_conductivity=conductivity,
            is_relevant=is_relevant,
            ghfdb_id=ghfdb_id if published else None,
        )

        for correction_type in HeatFlowCorrection.CorrectionTypeChoices.values:
            if correction_type == missing_correction:
                continue
            HeatFlowCorrection.objects.create(
                heat_flow=child,
                correction_type=correction_type,
                status="",
            )

    return child


def build_published_chain(dataset, *, published=True, ghfdb_id=1, **child_kwargs):
    """Build one complete site -> parent -> child chain (FS-006)."""
    parent = build_site_and_parent(dataset, published=published, ghfdb_id=ghfdb_id)
    return build_child(
        dataset, parent, published=published, ghfdb_id=ghfdb_id, **child_kwargs
    )


@pytest.fixture
def published_chain(dataset):
    return build_published_chain(dataset)


@pytest.fixture
def published_chains(dataset):
    # Callable building *n* complete, published record chains (FS-006).

    def build(count):
        return [
            build_published_chain(dataset, ghfdb_id=index)
            for index in range(1, count + 1)
        ]

    return build


@pytest.fixture
def unpublished_chain(dataset):
    # One complete chain with no published identifier at either level. This is what
    # FS-006 US-1 scenario 6 and US-2 scenario 4 are proven against.
    return build_published_chain(dataset, published=False)


@pytest.fixture
def chain_without_gradient(dataset):
    return build_published_chain(dataset, include_gradient=False)


@pytest.fixture
def chain_without_conductivity(dataset):
    return build_published_chain(dataset, include_conductivity=False)


@pytest.fixture
def chain_without_probe_metadata(dataset):
    return build_published_chain(dataset, include_probe_metadata=False)


@pytest.fixture
def chain_missing_correction(dataset):
    # Callable building a published chain missing one named correction type .

    def build(correction_type):
        return build_published_chain(dataset, missing_correction=correction_type)

    return build


@pytest.fixture
def sites_by_contribution(dataset):
    # Four sites covering FS-006 US-2 scenario 2's contribution shapes. Returns a dict
    # keyed by shape name: every determination contributing, some, none, and one site
    # with no determinations at all.
    purposes = list(concepts(vocabularies.EXPLORATION_PURPOSE)[:2])

    def make_site(name, relevance_flags, ghfdb_id):
        parent = build_site_and_parent(dataset, name=name, ghfdb_id=ghfdb_id)
        for offset, is_relevant in enumerate(relevance_flags, start=1):
            build_child(
                dataset,
                parent,
                is_relevant=is_relevant,
                ghfdb_id=ghfdb_id * 10 + offset,
                name=f"{name} child {offset}",
            )
        return parent

    all_contributing = make_site("All contributing", [True, True], ghfdb_id=1)
    all_contributing.sample.explo_purpose.set(purposes)

    some_contributing = make_site("Some contributing", [True, False], ghfdb_id=2)
    none_contributing = make_site("None contributing", [False, False], ghfdb_id=3)
    no_determinations = make_site("No determinations", [], ghfdb_id=4)

    return {
        "all_contributing": all_contributing,
        "some_contributing": some_contributing,
        "none_contributing": none_contributing,
        "no_determinations": no_determinations,
    }


@pytest.fixture
def staff_client(client, db):
    # A logged-in staff user holding view permission on both GHFDB proxies and nothing
    # more .
    from django.contrib.auth import get_user_model
    from django.contrib.auth.models import Permission

    user = get_user_model().objects.create_user(
        email="ghfdb-staff-viewer@example.com",
        password="ghfdb-staff-viewer-password",
        is_staff=True,
    )
    permissions = Permission.objects.filter(
        content_type__app_label="ghfdb",
        codename__in=["view_ghfdbchild", "view_ghfdbparent"],
    )
    user.user_permissions.set(permissions)
    client.force_login(user)
    return client


@pytest.fixture
def data_curator_client(client, db):
    # A logged-in user carrying the shipped Data Curator role, which holds
    # `measurement.view_measurement` at the model level rather than against any one
    # record.
    from django.contrib.auth.models import Group
    from fairdm.factories import UserFactory

    user = UserFactory()
    user.groups.add(Group.objects.get(name="Data Curator"))
    client.force_login(user)
    return client


@pytest.fixture
def constant_query_count(django_assert_num_queries):
    # Assert a callable's query count does not grow with row count (FS-006).

    def assert_constant(build, call, low=2, high=4):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        build(low)
        # A cold process pays a one-off ContentType lookup on the first call, so
        # call() once, uncounted, before the baseline measures steady-state cost.
        call()
        with CaptureQueriesContext(connection) as baseline:
            call()

        build(high)
        with django_assert_num_queries(len(baseline.captured_queries)):
            call()

    return assert_constant


def purposes(*names):
    """The exploration purpose concepts with these names."""
    found = concepts(vocabularies.EXPLORATION_PURPOSE)
    return [
        found.get(uri=term(vocabularies.EXPLORATION_PURPOSE, name)) for name in names
    ]


def make_parent(dataset, ghfdb_id, *, purpose=(), site=None, **record):
    """One parent on its own site. ``site`` and ``record`` set the site's and the
    parent's fields; ``purpose`` names the site's exploration purposes."""
    site = HeatFlowSiteFactory(
        dataset=dataset, explo_purpose=purposes(*purpose), **(site or {})
    )
    parent = ParentHeatFlowFactory(
        dataset=dataset, sample=site, ghfdb_id=ghfdb_id, **record
    )
    return parent


def parents():
    """GHFDB parents shaped as the table reads them, with all children counted."""
    return (
        GHFDBParent.objects.as_ghfdb_flat()
        .with_child_counts()
        .prefetch_related("sample__heatflowsite__explo_purpose")
    )
