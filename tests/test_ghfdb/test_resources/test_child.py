# Tests for GHFDBChildImportResource.

import pytest
import tablib
from fairdm.core.vocabularies import IGSN

# Helpers: row data mirrors what the full GHFDB flat row looks like

PARENT_ROW = {
    "ID_parent": "1",
    "q": "70.0",
    "q_uncertainty": "5.0",
    "name": "Test Site Alpha",
    "lat_NS": "48.0",
    "long_EW": "11.0",
    "elevation": "500",
    "environment": "Onshore (continental)",
    "p_comment": "",
    "corr_HP_flag": "No",
    "total_depth_MD": "",
    "total_depth_TVD": "",
    "explo_method": "",
    "explo_purpose": "",
    "Country": "Germany",
    "Region": "",
    "Continent": "Europe",
    "Domain": "",
}

CHILD_ROW = {
    "ID": "1",
    "ID_parent": "1",
    "qc": "70.0",
    "qc_uncertainty": "5.0",
    "q_method": "",
    "q_top": "0",
    "q_bottom": "500",
    "probe_penetration": "",
    "probe_length": "",
    "probe_tilt": "",
    "expedition": "",
    "probe_type": "",
    "Surface_temperature": "",
    "relevant_child": "Yes",
    "c_comment": "",
    "corr_IS_flag": "No",
    "corr_T_flag": "corrected",
    "corr_S_flag": "No",
    "corr_E_flag": "No",
    "corr_TOPO_flag": "No",
    "corr_PAL_flag": "No",
    "corr_SUR_flag": "No",
    "corr_CONV_flag": "No",
    "corr_HR_flag": "No",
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
    "publication_reference": "",
    "data_reference": "",
    "q_date": "",
    "igsn": "",
}


def make_dataset(*rows):
    """Build a tablib Dataset from dicts with matching headers."""
    headers = list(rows[0].keys())
    ds = tablib.Dataset(headers=headers)
    for row in rows:
        ds.append([row[h] for h in headers])
    return ds


def import_parents(dataset):
    """Pre-import the parent rows needed by child tests."""
    from project.ghfdb.resources import GHFDBParentImportResource

    resource = GHFDBParentImportResource()
    ds = make_dataset(PARENT_ROW)
    resource.import_data(ds, dry_run=False, raise_errors=True, fairdm_dataset=dataset)


@pytest.mark.django_db
class TestGHFDBChildImportResourceImport:
    def test_import_creates_heatflow(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        ds = make_dataset(CHILD_ROW)
        result = resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert not result.has_errors(), result.invalid_rows
        assert HeatFlow.objects.filter(ghfdb_id=1).exists()

    def test_a_row_with_an_id_is_named_by_it(self, dataset):
        # Every determination carries a name.
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(CHILD_ROW),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        assert not result.has_errors(), result.invalid_rows
        assert HeatFlow.objects.get(ghfdb_id=1).name == "1"

    def test_parent_fk_resolved_via_id_parent(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        ds = make_dataset(CHILD_ROW)
        resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        child = HeatFlow.objects.get(ghfdb_id=1)
        assert child.parent is not None
        assert child.parent.ghfdb_id == 1

    def test_upsert_on_ghfdb_id(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        ds = make_dataset(CHILD_ROW)
        resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )
        resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert HeatFlow.objects.filter(ghfdb_id=1).count() == 1

    def test_after_save_creates_9_corrections(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        ds = make_dataset(CHILD_ROW)
        resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        child = HeatFlow.objects.get(ghfdb_id=1)
        assert child.corrections.count() == 9

    def test_correction_values_match_row(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        ds = make_dataset(CHILD_ROW)
        resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        child = HeatFlow.objects.get(ghfdb_id=1)
        t_corr = child.corrections.get(correction_type="T")
        assert t_corr.status != ""

    def test_gradient_created_when_t_grad_mean_set(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        ds = make_dataset(CHILD_ROW)
        resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        child = HeatFlow.objects.get(ghfdb_id=1)
        assert child.thermal_gradient is not None

    def test_conductivity_created_when_tc_mean_set(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        ds = make_dataset(CHILD_ROW)
        resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        child = HeatFlow.objects.get(ghfdb_id=1)
        assert child.thermal_conductivity is not None

    def test_gradient_skipped_when_empty(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["T_grad_mean"] = ""

        resource = GHFDBChildImportResource()
        ds = make_dataset(row)
        resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        child = HeatFlow.objects.get(ghfdb_id=1)
        assert child.thermal_gradient is None

    def test_conductivity_skipped_when_empty(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["tc_mean"] = ""

        resource = GHFDBChildImportResource()
        ds = make_dataset(row)
        resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        child = HeatFlow.objects.get(ghfdb_id=1)
        assert child.thermal_conductivity is None

    def test_geo_stratigraphy_imports_to_age_field(self, dataset):
        # FS-009 US-5 scenario 8 regression: geo_stratigraphy='Holocene' must import
        # without error and store the matched Concept on HeatFlowInterval.age — not on
        # HeatFlowInterval.stratigraphy (which maps to stratigraphy.StratigraphicUnit).
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["geo_stratigraphy"] = "Holocene"

        resource = GHFDBChildImportResource()
        ds = make_dataset(row)
        result = resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        # Import must complete without row-level errors
        assert not result.has_errors(), (
            f"Import raised errors for geo_stratigraphy='Holocene': {result.invalid_rows}"
        )

        child = HeatFlow.objects.get(ghfdb_id=1)
        interval = child.sample  # HeatFlowInterval
        # age (ConceptManyToManyField) must be populated
        assert interval.age.count() > 0, (
            "HeatFlowInterval.age must be populated after importing geo_stratigraphy='Holocene'"
        )
        # stratigraphy (separate M2M → stratigraphy.StratigraphicUnit) must remain empty
        assert interval.stratigraphy.count() == 0, (
            "HeatFlowInterval.stratigraphy must NOT be populated by geo_stratigraphy import"
        )

    def test_surface_temperature_stored_from_the_renamed_column(self, dataset):
        # The 2026.03 template's ``Surface_temperature`` column (C24, was
        # ``water_temperature``) stores onto ``HeatFlow.surface_temperature``.
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["Surface_temperature"] = "12.5"

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert not result.has_errors(), result.invalid_rows
        child = HeatFlow.objects.get(ghfdb_id=1)
        assert float(child.surface_temperature.magnitude) == pytest.approx(12.5)

    def test_gradient_absolute_temperatures_stored_from_row(self, dataset):
        # The 2026.03 template's four new columns (C50-C53) store onto the
        # ``ThermalGradient`` created for the row, alongside the gradient itself.
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["T_top_mean"] = "8.2"
        row["T_top_uncertainty"] = "0.5"
        row["T_bot_mean"] = "45.7"
        row["T_bot_uncertainty"] = "0.8"

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert not result.has_errors(), result.invalid_rows
        gradient = HeatFlow.objects.get(ghfdb_id=1).thermal_gradient
        assert gradient is not None
        assert float(gradient.temperature_top.magnitude) == pytest.approx(8.2)
        assert float(gradient.temperature_top_uncertainty.magnitude) == pytest.approx(
            0.5
        )
        assert float(gradient.temperature_bottom.magnitude) == pytest.approx(45.7)
        assert float(
            gradient.temperature_bottom_uncertainty.magnitude
        ) == pytest.approx(0.8)

    def test_gradient_absolute_temperatures_not_stored_when_t_grad_mean_empty(
        self, dataset
    ):
        # T_grad_mean is the sentinel ``GradientWidget`` uses to decide whether to
        # create a ``ThermalGradient`` at all (004's D23,
        # specs/009-importing-an-upload-template/decisions.md).
        import_parents(dataset)
        from heat_flow.models import HeatFlow, ThermalGradient

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["T_grad_mean"] = ""
        row["T_top_mean"] = "8.2"
        row["T_bot_mean"] = "45.7"

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert not result.has_errors(), result.invalid_rows
        child = HeatFlow.objects.get(ghfdb_id=1)
        assert child.thermal_gradient is None
        assert not ThermalGradient.objects.exists()


@pytest.mark.django_db
class TestGHFDBChildImportAcceptsUnstoredColumns:
    # FS-009 US-4 scenario 6: the reviewer columns are accepted without being stored,
    # and their presence is not an error. ``ID`` (``ghfdb_id``) is covered elsewhere;
    # this covers the three reviewer columns specifically.

    def test_reviewer_columns_do_not_cause_an_error(self, dataset):
        # Reviewer_name/Reviewer_comment/Review_date are not CHILD_COLUMNS fields, so
        # their presence in the row must not raise or block the import.
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import (
            GHFDBChildImportResource,
            GHFDBParentImportResource,
        )

        GHFDBParentImportResource().import_data(
            make_dataset(PARENT_ROW),
            dry_run=False,
            raise_errors=True,
            fairdm_dataset=dataset,
        )

        row = dict(CHILD_ROW)
        row["Reviewer_name"] = "Jane Reviewer"
        row["Reviewer_comment"] = "Looks fine"
        row["Review_date"] = "2026-01-01"

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        assert not result.has_errors(), result.invalid_rows
        assert HeatFlow.objects.filter(ghfdb_id=1).exists()


@pytest.mark.django_db
class TestGHFDBChildProbeMetadata:
    def test_probe_metadata_created_when_penetration_set(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow, ProbeMetadata

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["probe_penetration"] = "3.5"

        resource = GHFDBChildImportResource()
        ds = make_dataset(row)
        resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        child = HeatFlow.objects.get(ghfdb_id=1)
        assert ProbeMetadata.objects.filter(interval=child.sample).exists()

    def test_a_probe_type_is_stored_with_the_other_probe_columns(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow, ProbeMetadata

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["probe_type"] = "Hybrid Lister-Outrigger probe (HyLO)"
        row["probe_length"] = "3.5"

        result = GHFDBChildImportResource().import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert not result.has_errors(), result.row_errors()
        child = HeatFlow.objects.get(ghfdb_id=1)
        metadata = ProbeMetadata.objects.get(interval=child.sample)
        assert [concept.pref_label for concept in metadata.probe_type.all()] == [
            "Hybrid Lister-Outrigger probe (HyLO)"
        ]
        assert float(metadata.length.magnitude) == pytest.approx(3.5)

    def test_a_row_with_only_a_probe_type_stores_probe_metadata(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow, ProbeMetadata

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["probe_type"] = "Hybrid Lister-Outrigger probe (HyLO)"

        GHFDBChildImportResource().import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        child = HeatFlow.objects.get(ghfdb_id=1)
        metadata = ProbeMetadata.objects.get(interval=child.sample)
        assert metadata.probe_type.count() == 1

    def test_a_probe_type_that_is_not_a_term_refuses_the_row(self, dataset):
        import_parents(dataset)
        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["probe_type"] = "not a probe"

        result = GHFDBChildImportResource().import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert result.has_errors()
        assert "Column 'probe_type'" in str(result.row_errors()[0][1][0].error)

    @pytest.mark.parametrize(
        "column", ["probe_penetration", "probe_length", "probe_tilt"]
    )
    def test_a_probe_quantity_that_is_not_a_number_refuses_the_row(
        self, dataset, column
    ):
        import_parents(dataset)
        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row[column] = "3,5"

        result = GHFDBChildImportResource().import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert result.has_errors()
        assert f"Column '{column}'" in str(result.row_errors()[0][1][0].error)

    def test_probe_metadata_not_created_when_empty(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow, ProbeMetadata

        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        ds = make_dataset(CHILD_ROW)  # probe_penetration = ""
        resource.import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        child = HeatFlow.objects.get(ghfdb_id=1)
        assert not ProbeMetadata.objects.filter(interval=child.sample).exists()


@pytest.mark.django_db
class TestGHFDBChildTemplateNoIdRegression:
    # Regression coverage for standard uploads without ID columns.

    def test_no_id_rows_reimport_upserts_via_natural_key(self, dataset):
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import (
            GHFDBChildImportResource,
            GHFDBParentImportResource,
        )

        parent_row = dict(PARENT_ROW)
        parent_row["ID_parent"] = ""
        GHFDBParentImportResource().import_data(
            make_dataset(parent_row),
            dry_run=False,
            raise_errors=True,
            fairdm_dataset=dataset,
        )

        child_row = dict(CHILD_ROW)
        child_row["ID"] = ""
        child_row["ID_parent"] = ""
        child_row["lat_NS"] = "48.0"
        child_row["long_EW"] = "11.0"
        child_row["publication_reference"] = "Ref A"

        resource = GHFDBChildImportResource()
        first = resource.import_data(
            make_dataset(child_row),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )
        assert not first.has_errors(), first.invalid_rows

        child_row_update = dict(child_row)
        child_row_update["qc"] = "75.2"
        second = resource.import_data(
            make_dataset(child_row_update),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )
        assert not second.has_errors(), second.invalid_rows

        assert HeatFlow.objects.count() == 1
        child = HeatFlow.objects.first()
        assert child is not None
        assert float(child.value.magnitude) == pytest.approx(75.2)

    def test_no_id_rows_keep_distinct_publication_references(self, dataset):
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import (
            GHFDBChildImportResource,
            GHFDBParentImportResource,
        )

        parent_row = dict(PARENT_ROW)
        parent_row["ID_parent"] = ""
        GHFDBParentImportResource().import_data(
            make_dataset(parent_row),
            dry_run=False,
            raise_errors=True,
            fairdm_dataset=dataset,
        )

        child_base = dict(CHILD_ROW)
        child_base["ID"] = ""
        child_base["ID_parent"] = ""
        child_base["lat_NS"] = "48.0"
        child_base["long_EW"] = "11.0"

        row_a = dict(child_base)
        row_a["publication_reference"] = "Ref A"

        row_b = dict(child_base)
        row_b["publication_reference"] = "Ref B"

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row_a, row_b),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        assert not result.has_errors(), result.invalid_rows
        assert HeatFlow.objects.count() == 2


@pytest.mark.django_db
class TestGHFDBChildAbsentHeaderRegression:
    def test_absent_id_and_id_parent_headers_do_not_raise_header_error(self, dataset):
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import (
            GHFDBChildImportResource,
            GHFDBParentImportResource,
        )

        parent_row = {k: v for k, v in PARENT_ROW.items() if k != "ID_parent"}
        GHFDBParentImportResource().import_data(
            make_dataset(parent_row),
            dry_run=False,
            raise_errors=True,
            fairdm_dataset=dataset,
        )

        child_row = {k: v for k, v in CHILD_ROW.items() if k not in ("ID", "ID_parent")}
        child_row["lat_NS"] = "48.0"
        child_row["long_EW"] = "11.0"
        child_row["publication_reference"] = "Ref A"
        ds = make_dataset(child_row)
        assert "ID" not in ds.headers
        assert "ID_parent" not in ds.headers

        result = GHFDBChildImportResource().import_data(
            ds, dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert not result.has_errors(), result.invalid_rows
        assert HeatFlow.objects.count() == 1

    def test_absent_id_headers_reimport_upserts_via_natural_key(self, dataset):
        # Re-import without ID/ID_parent headers updates rather than duplicates.
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import (
            GHFDBChildImportResource,
            GHFDBParentImportResource,
        )

        parent_row = {k: v for k, v in PARENT_ROW.items() if k != "ID_parent"}
        GHFDBParentImportResource().import_data(
            make_dataset(parent_row),
            dry_run=False,
            raise_errors=True,
            fairdm_dataset=dataset,
        )

        child_row = {k: v for k, v in CHILD_ROW.items() if k not in ("ID", "ID_parent")}
        child_row["lat_NS"] = "48.0"
        child_row["long_EW"] = "11.0"
        child_row["publication_reference"] = "Ref A"

        GHFDBChildImportResource().import_data(
            make_dataset(child_row),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        child_row_update = dict(child_row)
        child_row_update["qc"] = "77.7"
        result = GHFDBChildImportResource().import_data(
            make_dataset(child_row_update),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        assert not result.has_errors(), result.invalid_rows
        assert HeatFlow.objects.count() == 1
        child = HeatFlow.objects.first()
        assert child is not None
        assert float(child.value.magnitude) == pytest.approx(77.7)


@pytest.mark.django_db
class TestGHFDBAutoChildKeyRegression:
    # FS-009 US-8 scenario 7 regression: synthetic key must not pollute HeatFlow fields
    # after no-ID import.

    def test_no_auto_child_in_name_after_no_id_import(self, dataset):
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import (
            GHFDBChildImportResource,
            GHFDBParentImportResource,
        )

        parent_row = {k: v for k, v in PARENT_ROW.items() if k != "ID_parent"}
        GHFDBParentImportResource().import_data(
            make_dataset(parent_row),
            dry_run=False,
            raise_errors=True,
            fairdm_dataset=dataset,
        )

        child_row = {k: v for k, v in CHILD_ROW.items() if k not in ("ID", "ID_parent")}
        child_row["lat_NS"] = "48.0"
        child_row["long_EW"] = "11.0"
        child_row["publication_reference"] = "Ref A"

        result = GHFDBChildImportResource().import_data(
            make_dataset(child_row),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        assert not result.has_errors(), result.invalid_rows
        for child in HeatFlow.objects.all():
            assert "AUTO_CHILD:" not in (child.name or ""), (
                f"HeatFlow.name contains synthetic key: {child.name!r}"
            )

    def test_no_auto_child_in_dry_run_id_column(self, dataset):
        from project.ghfdb.resources import (
            GHFDBChildImportResource,
            GHFDBParentImportResource,
        )

        parent_row = {k: v for k, v in PARENT_ROW.items() if k != "ID_parent"}
        GHFDBParentImportResource().import_data(
            make_dataset(parent_row),
            dry_run=False,
            raise_errors=True,
            fairdm_dataset=dataset,
        )

        child_row = {k: v for k, v in CHILD_ROW.items() if k not in ("ID", "ID_parent")}
        child_row["lat_NS"] = "48.0"
        child_row["long_EW"] = "11.0"
        child_row["publication_reference"] = "Ref A"

        result = GHFDBChildImportResource().import_data(
            make_dataset(child_row),
            dry_run=True,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        assert not result.has_errors(), result.invalid_rows
        for row_result in result.rows:
            for diff_entry in row_result.diff:
                assert "AUTO_CHILD:" not in str(diff_entry), (
                    f"Dry-run diff contains synthetic AUTO_CHILD key: {diff_entry!r}"
                )


class TestGHFDBChildColumnOrderRegression:
    # FS-009 US-12 scenario 1 regression: get_user_visible_fields() must follow
    # GHFDB_COLUMN_ORDER.

    def test_get_user_visible_fields_follows_ghfdb_column_order(self):
        from project.ghfdb.constants import GHFDB_COLUMN_ORDER
        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        visible_fields = resource.get_user_visible_fields()
        col_names_lower = [f.column_name.lower() for f in visible_fields]

        # Extract only those column_names (lowercased) that appear in GHFDB_COLUMN_ORDER (lowercased)
        ghfdb_order_lower = [c.lower() for c in GHFDB_COLUMN_ORDER]
        ordered_present = [c for c in col_names_lower if c in ghfdb_order_lower]
        # They must appear in the exact order defined by GHFDB_COLUMN_ORDER
        expected_order = [c for c in ghfdb_order_lower if c in col_names_lower]
        assert ordered_present == expected_order, (
            f"Column order mismatch.\nGot: {ordered_present}\nExpected: {expected_order}"
        )


# FS-009 US-12 scenario 1: case-sensitive column-name ordering regression


class TestBUG010ColumnOrderCaseSensitivity:
    # Get_user_visible_fields() must lowercase both dict keys and column_name. With the
    # old code ``order = {col: i for i, col in enumerate(GHFDB_COLUMN_ORDER)}``,
    # mixed-case keys like 'T_grad_mean' or 'lat_NS' are stored as-is.

    def test_mixed_case_columns_not_sorted_to_end(self):
        # Fields with mixed-case column_name (T_grad_mean, lat_NS) must not accumulate
        # at the tail of get_user_visible_fields() — they must appear in
        # GHFDB_COLUMN_ORDER relative order, before later columns in the same order .
        from project.ghfdb.constants import GHFDB_COLUMN_ORDER
        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        visible = resource.get_user_visible_fields()
        col_names = [f.column_name for f in visible]

        # Build canonical position mapping (lowercase → canonical index)
        canonical = {col.lower(): i for i, col in enumerate(GHFDB_COLUMN_ORDER)}

        # Check that mixed-case fields appear in GHFDB_COLUMN_ORDER relative order
        # by verifying each comes before tc_strategy (which is near the end of CHILD_COLUMNS)
        late_sentinel = "tc_strategy"
        if late_sentinel not in col_names:
            pytest.skip(
                f"Sentinel column '{late_sentinel}' not in visible fields; skipping order check"
            )

        sentinel_idx = col_names.index(late_sentinel)
        for mixed_case_col in ("T_grad_mean", "corr_IS_flag", "T_number"):
            if mixed_case_col not in col_names:
                continue
            idx = col_names.index(mixed_case_col)
            can_mixed = canonical.get(mixed_case_col.lower(), len(GHFDB_COLUMN_ORDER))
            can_sentinel = canonical.get(late_sentinel.lower(), len(GHFDB_COLUMN_ORDER))
            if can_mixed < can_sentinel:
                assert idx < sentinel_idx, (
                    f"Field '{mixed_case_col}' is at position {idx} but sentinel '{late_sentinel}' "
                    f"is at {sentinel_idx}. Mixed-case field must come before '{late_sentinel}' "
                    f"according to GHFDB_COLUMN_ORDER."
                )

    def test_t_grad_mean_not_last(self):
        # T_grad_mean must not be sorted to the end of get_user_visible_fields(). With
        # the old bug, mixed-case columns sorted to position len(GHFDB_COLUMN_ORDER)
        # (the fallback value), landing at the very tail of the list.
        from project.ghfdb.resources import GHFDBChildImportResource

        resource = GHFDBChildImportResource()
        visible = resource.get_user_visible_fields()
        col_names = [f.column_name for f in visible]

        if "T_grad_mean" not in col_names:
            pytest.skip("T_grad_mean field not present in visible fields")

        late_sentinel = "tc_strategy"
        if late_sentinel not in col_names:
            pytest.skip(f"Sentinel column '{late_sentinel}' not in visible fields")

        idx = col_names.index("T_grad_mean")
        sentinel_idx = col_names.index(late_sentinel)
        assert idx < sentinel_idx, (
            f"'T_grad_mean' sorted to position {idx} (after sentinel '{late_sentinel}' at {sentinel_idx}). "
            f"Lookup dict must lowercase keys: {{col.lower(): i for i, col in enumerate(GHFDB_COLUMN_ORDER)}} (FS-009 US-12 scenario 1)"
        )


@pytest.mark.django_db
class TestGHFDBChildPrivateDatasetRegression:
    def test_import_attaches_records_to_a_private_dataset(self, dataset):
        from fairdm.utils.choices import Visibility
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        assert dataset.visibility == Visibility.PRIVATE
        import_parents(dataset)

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(CHILD_ROW),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        assert not result.has_errors(), [
            (line, [str(e.error) for e in errors])
            for line, errors in result.row_errors()
        ]
        assert HeatFlow.objects.get(ghfdb_id=1).dataset == dataset


@pytest.mark.django_db
class TestGHFDBChildMultipleDeterminationsPerSite:
    # FS-009 US-5 scenario 1: rows describing two determinations at one coordinate pair
    # produce two determinations beneath one site, each with its own depth interval.

    def test_two_child_rows_produce_two_determinations_with_distinct_intervals(
        self, dataset
    ):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row_a = dict(CHILD_ROW)
        row_a["ID"] = "1"
        row_a["q_top"] = "0"
        row_a["q_bottom"] = "500"

        row_b = dict(CHILD_ROW)
        row_b["ID"] = "2"
        row_b["q_top"] = "500"
        row_b["q_bottom"] = "1000"

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row_a, row_b),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        assert not result.has_errors(), result.invalid_rows

        child_a = HeatFlow.objects.get(ghfdb_id=1)
        child_b = HeatFlow.objects.get(ghfdb_id=2)

        # Both determinations sit beneath the one site the parent pass created.
        assert child_a.parent_id == child_b.parent_id
        assert child_a.parent.sample_id == child_b.parent.sample_id

        # Each has its own depth interval, not a shared one.
        assert child_a.sample_id != child_b.sample_id
        assert float(child_a.sample.top.magnitude) == pytest.approx(0.0)
        assert float(child_a.sample.bottom.magnitude) == pytest.approx(500.0)
        assert float(child_b.sample.top.magnitude) == pytest.approx(500.0)
        assert float(child_b.sample.bottom.magnitude) == pytest.approx(1000.0)


@pytest.mark.django_db
class TestGHFDBChildSubMeasurementsPerDetermination:
    # FS-009 US-5 scenario 2: gradient, conductivity, correction and probe values land
    # against their own determination, using the template's real column names (T_grad_*,
    # tc_*, corr_*_flag, probe_*) rather than invented ones.

    def test_two_determinations_keep_distinct_sub_measurement_values(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow, ProbeMetadata

        from project.ghfdb.resources import GHFDBChildImportResource

        row_a = dict(CHILD_ROW)
        row_a["ID"] = "1"
        row_a["q_top"] = "0"
        row_a["q_bottom"] = "500"
        row_a["T_grad_mean"] = "20.0"
        row_a["tc_mean"] = "2.0"
        row_a["corr_T_flag"] = "corrected"
        row_a["corr_S_flag"] = "No"
        row_a["probe_penetration"] = "3.0"

        row_b = dict(CHILD_ROW)
        row_b["ID"] = "2"
        row_b["q_top"] = "500"
        row_b["q_bottom"] = "1000"
        row_b["T_grad_mean"] = "40.0"
        row_b["tc_mean"] = "4.0"
        row_b["corr_T_flag"] = "No"
        row_b["corr_S_flag"] = "Yes"
        row_b["probe_penetration"] = "6.0"

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row_a, row_b),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        assert not result.has_errors(), result.invalid_rows

        child_a = HeatFlow.objects.get(ghfdb_id=1)
        child_b = HeatFlow.objects.get(ghfdb_id=2)

        # Gradient (T_grad_mean) is stored on each determination's own record.
        assert float(child_a.thermal_gradient.value.magnitude) == pytest.approx(20.0)
        assert float(child_b.thermal_gradient.value.magnitude) == pytest.approx(40.0)

        # Conductivity (tc_mean) likewise.
        assert float(child_a.thermal_conductivity.value.magnitude) == pytest.approx(2.0)
        assert float(child_b.thermal_conductivity.value.magnitude) == pytest.approx(4.0)

        # Corrections (corr_T_flag / corr_S_flag) do not bleed across determinations.
        a_t = child_a.corrections.get(correction_type="T")
        b_t = child_b.corrections.get(correction_type="T")
        assert a_t.status != ""
        assert b_t.status == ""

        a_s = child_a.corrections.get(correction_type="S")
        b_s = child_b.corrections.get(correction_type="S")
        assert a_s.status == ""
        assert b_s.status != ""

        # Probe metadata (probe_penetration) is keyed to each determination's interval.
        pm_a = ProbeMetadata.objects.get(interval=child_a.sample)
        pm_b = ProbeMetadata.objects.get(interval=child_b.sample)
        assert float(pm_a.penetration.magnitude) == pytest.approx(3.0)
        assert float(pm_b.penetration.magnitude) == pytest.approx(6.0)


@pytest.mark.django_db
class TestGHFDBChildRelevantChildFlag:
    # FS-009 US-5 scenario 3: `relevant_child` names exactly the children that fed the
    # parent value, and no others.

    def test_relevant_child_marks_exactly_the_contributing_children(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row_a = dict(CHILD_ROW)
        row_a["ID"] = "1"
        row_a["q_top"] = "0"
        row_a["q_bottom"] = "500"
        row_a["relevant_child"] = "Yes"

        row_b = dict(CHILD_ROW)
        row_b["ID"] = "2"
        row_b["q_top"] = "500"
        row_b["q_bottom"] = "1000"
        row_b["relevant_child"] = "No"

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row_a, row_b),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        assert not result.has_errors(), result.invalid_rows

        child_a = HeatFlow.objects.get(ghfdb_id=1)
        child_b = HeatFlow.objects.get(ghfdb_id=2)

        # The child that fed the parent value is marked...
        assert child_a.is_relevant is True
        # ...and the one that did not is not.
        assert child_b.is_relevant is False


@pytest.mark.django_db
class TestGHFDBChildObjectsAttachToNamedDataset:
    # FS-009 US-5: every child object the import creates is attached to the dataset the
    # caller named, not to whatever the parent pass happened to resolve, proven against
    # a database holding a second, decoy dataset.

    def test_child_objects_attach_to_named_dataset_not_a_decoy(self, dataset):
        from fairdm.factories import DatasetFactory

        decoy = DatasetFactory()

        import_parents(dataset)
        from heat_flow.models import HeatFlow, ProbeMetadata

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["T_grad_mean"] = "25.0"
        row["tc_mean"] = "2.5"
        row["probe_penetration"] = "3.5"

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert not result.has_errors(), result.invalid_rows

        child = HeatFlow.objects.get(ghfdb_id=1)
        interval = child.sample
        gradient = child.thermal_gradient
        conductivity = child.thermal_conductivity
        probe = ProbeMetadata.objects.get(interval=interval)

        # The determination and every related object holding a dataset
        # reference belongs to the named dataset, never the decoy.
        assert child.dataset == dataset
        assert child.dataset != decoy
        assert interval.dataset == dataset
        assert gradient.dataset == dataset
        assert conductivity.dataset == dataset

        # ProbeMetadata and HeatFlowCorrection hold no dataset FK of their
        # own — they are reached only through the interval/heat_flow FK
        # already asserted above.
        assert not hasattr(probe, "dataset")
        assert not hasattr(child.corrections.first(), "dataset")


VALID_IGSN = "10.60516/AU1101"


@pytest.mark.django_db
class TestGHFDBChildImportResourceIGSN:
    # A child row's ``Ref_IGSN`` becomes a ``SampleIdentifier`` on that row's interval
    # (FS-009 US-5 scenario 11).

    def test_a_valid_igsn_is_stored_on_the_intervals_identifiers(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["Ref_IGSN"] = VALID_IGSN

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert not result.has_errors(), result.invalid_rows
        child = HeatFlow.objects.get(ghfdb_id=1)
        identifiers = list(child.sample.identifiers.all())
        assert len(identifiers) == 1
        assert identifiers[0].type_id == IGSN
        assert identifiers[0].value == VALID_IGSN

    @pytest.mark.parametrize("blank_value", ["-", "", "   "])
    def test_a_blank_marker_stores_no_identifier(self, dataset, blank_value):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["Ref_IGSN"] = blank_value

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert not result.has_errors(), result.invalid_rows
        child = HeatFlow.objects.get(ghfdb_id=1)
        assert child.sample.identifiers.count() == 0

    def test_the_lowercase_igsn_spelling_is_read_the_same_way(self, dataset):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["Ref_IGSN"] = ""
        row["igsn"] = VALID_IGSN

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert not result.has_errors(), result.invalid_rows
        child = HeatFlow.objects.get(ghfdb_id=1)
        assert child.sample.identifiers.get(type_id=IGSN).value == VALID_IGSN

    def test_reimporting_the_same_row_does_not_fail_or_duplicate(self, dataset):
        # The reader upserts HeatFlow by ghfdb_id, but before_save_instance rebuilds a
        # fresh HeatFlowInterval on every save (FS-009 US-5 scenario 11), so the
        # interval a re-imported row resolves to is never the same row twice.
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["Ref_IGSN"] = VALID_IGSN

        resource = GHFDBChildImportResource()
        for _ in range(2):
            result = resource.import_data(
                make_dataset(row),
                dry_run=False,
                raise_errors=False,
                fairdm_dataset=dataset,
            )
            assert not result.has_errors(), result.invalid_rows

        child = HeatFlow.objects.get(ghfdb_id=1)
        assert child.sample.identifiers.count() == 1
        assert child.sample.identifiers.get(type_id=IGSN).value == VALID_IGSN

    def test_a_malformed_igsn_is_a_row_error_not_a_crash(self, dataset):
        import_parents(dataset)
        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["Ref_IGSN"] = "not-an-igsn"

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(row), dry_run=False, raise_errors=False, fairdm_dataset=dataset
        )

        assert result.has_errors()
        assert result.error_rows
        assert "IGSN" in str(result.error_rows[0].errors[0].error)

    def test_two_intervals_in_one_file_cannot_claim_the_same_igsn(self, dataset):
        # An IGSN names one physical sample, so two depth intervals sharing one is a
        # contributor's mistake and has to be reported.
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        first = dict(CHILD_ROW, ID="1", q_top="0", q_bottom="100")
        first["Ref_IGSN"] = VALID_IGSN
        second = dict(CHILD_ROW, ID="2", q_top="200", q_bottom="300")
        second["Ref_IGSN"] = VALID_IGSN

        resource = GHFDBChildImportResource()
        result = resource.import_data(
            make_dataset(first, second),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )

        assert result.has_errors()
        assert VALID_IGSN in str(result.error_rows[0].errors[0].error)

        # The file is refused whole, so neither row lands and no identifier
        # is left behind from the row that was read first.
        from fairdm.core.sample.models import SampleIdentifier

        assert not HeatFlow.objects.filter(ghfdb_id__in=[1, 2]).exists()
        assert not SampleIdentifier.objects.filter(value=VALID_IGSN).exists()

    def test_the_same_file_imported_twice_keeps_one_identifier(self, dataset):
        # The interval is rebuilt on every import, so the identifier moves to the new
        # one rather than colliding with itself.
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        row = dict(CHILD_ROW)
        row["Ref_IGSN"] = VALID_IGSN

        for _attempt in range(2):
            resource = GHFDBChildImportResource()
            result = resource.import_data(
                make_dataset(row),
                dry_run=False,
                raise_errors=False,
                fairdm_dataset=dataset,
            )
            assert not result.has_errors(), result.invalid_rows

        from fairdm.core.sample.models import SampleIdentifier

        assert SampleIdentifier.objects.filter(value=VALID_IGSN).count() == 1
        child = HeatFlow.objects.get(ghfdb_id=1)
        assert [identifier.value for identifier in child.sample.identifiers.all()] == [
            VALID_IGSN
        ]


@pytest.mark.django_db
class TestGHFDBChildCorrectionLabels:
    """A correction cell may carry the published status label as well as the key."""

    def import_row(self, dataset, **cells):
        import_parents(dataset)
        from heat_flow.models import HeatFlow

        from project.ghfdb.resources import GHFDBChildImportResource

        result = GHFDBChildImportResource().import_data(
            make_dataset({**CHILD_ROW, **cells}),
            dry_run=False,
            raise_errors=False,
            fairdm_dataset=dataset,
        )
        assert not result.has_errors(), result.invalid_rows
        child = HeatFlow.objects.get(ghfdb_id=1)
        return {c.correction_type: c.status for c in child.corrections.all()}

    @pytest.mark.parametrize(
        ("label", "status"),
        [
            ("[Present and corrected]", "present-corrected"),
            ("[Present and not corrected]", "present-uncorrected"),
            ("[Present not significant]", "present-insignificant"),
            ("[not recognized]", "unrecognized"),
        ],
    )
    @pytest.mark.parametrize("flag", ["corr_S_flag", "corr_SUR_flag", "corr_HR_flag"])
    def test_a_published_label_stores_its_status(self, dataset, flag, label, status):
        statuses = self.import_row(dataset, **{flag: label})

        correction_type = flag.removeprefix("corr_").removesuffix("_flag")
        assert statuses[correction_type] == status

    def test_a_label_is_read_like_a_vocabulary_cell(self, dataset):
        statuses = self.import_row(dataset, corr_E_flag="  [PRESENT and Corrected] ")

        assert statuses["E"] == "present-corrected"

    @pytest.mark.parametrize("cell", ["-", "[unspecified]", ""])
    def test_a_dash_or_blank_cell_stores_no_status(self, dataset, cell):
        statuses = self.import_row(dataset, corr_S_flag=cell)

        assert statuses["S"] == ""

    def test_a_label_the_type_refuses_stores_unspecified(self, dataset):
        # The temperature correction has no "present not significant".
        statuses = self.import_row(dataset, corr_T_flag="[Present not significant]")

        assert statuses["T"] == ""

    def test_a_label_of_another_flags_collection_stores_unspecified(self, dataset):
        # "Present and corrected" belongs to the effects, not to the in-situ flag.
        statuses = self.import_row(dataset, corr_IS_flag="[Present and corrected]")

        assert statuses["IS"] == ""

    def test_a_label_of_the_flags_own_collection_stores_its_status(self, dataset):
        statuses = self.import_row(dataset, corr_T_flag="[Tilt corrected]")

        assert statuses["T"] == "tilt-corrected"

    def test_keys_and_yes_no_shorthands_still_work(self, dataset):
        statuses = self.import_row(
            dataset,
            corr_S_flag="present-uncorrected",
            corr_E_flag="Yes",
            corr_TOPO_flag="No",
            corr_PAL_flag="unrecognized",
        )

        assert statuses["S"] == "present-uncorrected"
        assert statuses["E"] == "present-corrected"
        assert statuses["TOPO"] == ""
        assert statuses["PAL"] == "unrecognized"
