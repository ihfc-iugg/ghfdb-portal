# Tests for project.ghfdb.importers. Covers: - import_ghfdb_template() runs the parent
# pass then the child pass against the dataset the caller names, from either raw XLSX
# bytes or an already-parsed tablib.Dataset.

import pytest
import tablib
from heat_flow.vocabularies import identifier

ROW = {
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
    "ID": "1",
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
    "corr_T_flag": "No",
    "corr_S_flag": "No",
    "corr_E_flag": "No",
    "corr_TOPO_flag": "No",
    "corr_PAL_flag": "No",
    "corr_SUR_flag": "No",
    "corr_CONV_flag": "No",
    "corr_HR_flag": "No",
    "geo_lithology": "",
    "geo_stratigraphy": "",
    "T_grad_mean": "",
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
    "tc_mean": "",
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


def _build_official_xlsx(headers: list, data_rows: list[list]) -> bytes:
    """Build an in-memory XLSX with the official GHFDB layout: header on row
    6, unit/range rows on 7-8 (left blank here), data from row 9 —
    the layout ``GHFDBImportFormat`` (used internally by the entry point)
    reads."""
    from io import BytesIO

    import openpyxl

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "data list"

    for i in range(1, 6):
        ws.cell(row=i, column=1, value=f"Metadata row {i}")

    for col_idx, header in enumerate(headers, start=1):
        ws.cell(row=6, column=col_idx, value=header)

    for row_idx, row_values in enumerate(data_rows, start=9):
        for col_idx, value in enumerate(row_values, start=1):
            ws.cell(row=row_idx, column=col_idx, value=value)

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _corrected_official_template_bytes() -> bytes:
    """The real template fixture, with the two ADR 0003 misspellings in its
    header corrected and nothing else changed.

    The distributed template is refused on its header (ADR 0003), so a test
    that needs the import to read the real file all the way through has to
    correct those two cells first.
    """
    from io import BytesIO
    from pathlib import Path

    import openpyxl

    path = (
        Path(__file__).resolve().parents[1]
        / "fixtures"
        / "official_upload_template.xlsx"
    )
    workbook = openpyxl.load_workbook(path)
    corrections = {"tc_pT_fuction": "tc_pT_function", "Ref_ISGN": "Ref_IGSN"}
    for cell in workbook["data list"][6]:
        if cell.value in corrections:
            cell.value = corrections[cell.value]

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


@pytest.mark.django_db
class TestTheHeaderRefusesABeforeAnythingIsRead:
    # FS-009 US-2: the entry point refuses a file whose header is not the
    # official template's, before it reads a row and before it opens the transaction,
    # so nothing from a refused file lands.

    def test_a_file_missing_a_template_column_is_refused_and_the_column_named(
        self, dataset
    ):
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        short_row = {key: value for key, value in ROW.items() if key != "tc_mean"}

        with pytest.raises(ValueError) as excinfo:
            import_ghfdb_template(make_dataset(short_row), dataset)

        assert "tc_mean" in str(excinfo.value)
        assert not HeatFlowSite.objects.exists()
        assert not ParentHeatFlow.objects.exists()
        assert not HeatFlow.objects.exists()

    def test_a_file_carrying_a_column_the_template_does_not_have_is_refused(
        self, dataset
    ):
        from heat_flow.models import HeatFlowSite

        from project.ghfdb.importers import import_ghfdb_template

        with pytest.raises(ValueError) as excinfo:
            import_ghfdb_template(make_dataset({**ROW, "q_invented": "1"}), dataset)

        assert "q_invented" in str(excinfo.value)
        assert not HeatFlowSite.objects.exists()

    def test_the_misspelled_columns_of_the_distributed_template_are_refused(
        self, dataset
    ):
        # ADR 0003: a file produced from the currently distributed template carries
        # ``tc_pT_fuction`` and ``Ref_ISGN`` and is refused on them, rather than
        # silently mapped.
        from project.ghfdb.importers import import_ghfdb_template

        outdated = {
            **{
                key: value
                for key, value in ROW.items()
                if key not in ("tc_pT_function", "igsn")
            },
            "tc_pT_fuction": "",
            "Ref_ISGN": "",
        }

        with pytest.raises(ValueError) as excinfo:
            import_ghfdb_template(make_dataset(outdated), dataset)

        message = str(excinfo.value)
        assert "tc_pT_fuction" in message
        assert "Ref_ISGN" in message

    def test_the_official_template_itself_is_read(self, dataset):
        # The refusal is narrow enough to let the real thing through: a corrected copy
        # of the official template, header row and row label cell exactly as the
        # template carries them, is read rather than refused (FS-009 US-3).
        from project.ghfdb.importers import import_ghfdb_template

        # Returning at all is the assertion: a refused header raises before a
        # row is read. The blank example rows the template ships with have
        # row-level faults of their own, which is not what this covers.
        outcome = import_ghfdb_template(_corrected_official_template_bytes(), dataset)

        assert outcome.parent.base_errors == []
        assert outcome.child.base_errors == []


@pytest.mark.django_db
class TestImportGHFDBTemplate:
    # One callable, taking a file and a dataset, running both resources in the right
    # order inside one transaction.

    def test_runs_parent_then_child_pass_from_raw_file_bytes(self, dataset):
        # A raw XLSX file produces both the site+parent and the determination beneath
        # it, both attached to the named dataset.
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        xlsx_bytes = _build_official_xlsx(
            headers=list(ROW.keys()), data_rows=[list(ROW.values())]
        )

        outcome = import_ghfdb_template(xlsx_bytes, dataset)

        assert not outcome.has_errors(), (
            outcome.parent.invalid_rows,
            outcome.child.invalid_rows,
        )
        site = HeatFlowSite.objects.get(name="Test Site Alpha")
        parent = ParentHeatFlow.objects.get(ghfdb_id=1)
        child = HeatFlow.objects.get(ghfdb_id=1)
        assert parent.dataset_id == dataset.pk
        assert site.dataset_id == dataset.pk
        assert child.dataset_id == dataset.pk
        assert child.parent_id == parent.pk

    def test_accepts_an_already_parsed_dataset(self, dataset):
        # A caller already holding a parsed tablib.Dataset (the admin import wizard, for
        # instance) can pass it straight through.
        from heat_flow.models import HeatFlow, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        outcome = import_ghfdb_template(make_dataset(ROW), dataset)

        assert not outcome.has_errors(), (
            outcome.parent.invalid_rows,
            outcome.child.invalid_rows,
        )
        assert ParentHeatFlow.objects.filter(ghfdb_id=1).exists()
        assert HeatFlow.objects.filter(ghfdb_id=1).exists()

    def test_a_second_row_at_a_different_coordinate_pair_is_not_lost(self, dataset):
        # The parent resource's before_import() deduplicates its own working copy of the
        # rows; the child pass must still see every row, proving each pass gets its own
        # copy rather than sharing one that the parent pass has already mutated.
        from heat_flow.models import HeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        second_row = dict(ROW)
        second_row["ID_parent"] = "2"
        second_row["ID"] = "2"
        second_row["name"] = "Test Site Beta"
        second_row["lat_NS"] = "50.0"
        second_row["long_EW"] = "8.0"

        outcome = import_ghfdb_template(make_dataset(ROW, second_row), dataset)

        assert not outcome.has_errors(), (
            outcome.parent.invalid_rows,
            outcome.child.invalid_rows,
        )
        assert HeatFlow.objects.filter(ghfdb_id=1).exists()
        assert HeatFlow.objects.filter(ghfdb_id=2).exists()

    def test_refuses_when_no_dataset_is_named(self, dataset):
        # FS-009 US-1 holds through the entry point too: a dataset existing in the
        # database is not enough, the caller must name it.
        from heat_flow.models import HeatFlow, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        outcome = import_ghfdb_template(make_dataset(ROW), None)

        assert outcome.has_errors()
        assert not ParentHeatFlow.objects.exists()
        assert not HeatFlow.objects.exists()


@pytest.mark.django_db
class TestGHFDBTemplateRefusedWhole:
    # FS-009 US-6/#203, reproducing #190: a fault on a later row must not leave an
    # earlier row's data written.

    def test_a_later_row_fault_does_not_roll_back_an_earlier_row(self, dataset):
        # Two child rows; the second (later) row carries a value the model cannot store.
        # The first row's determination must not survive the import once the second row
        # faults — today it does.
        from heat_flow.models import HeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row2 = dict(ROW)
        row2["ID_parent"] = "2"
        row2["ID"] = "2"
        row2["name"] = "Test Site Beta"
        row2["lat_NS"] = "50.0"
        row2["long_EW"] = "8.0"
        row2["qc"] = "not-a-number"

        import_ghfdb_template(make_dataset(row1, row2), dataset)

        assert not HeatFlow.objects.filter(ghfdb_id=1).exists(), (
            "row 1 was written even though row 2, later in the same file, "
            "carried a fault the model cannot store (#190)"
        )

    def test_two_widely_separated_faults_are_both_reported_and_nothing_lands(
        self, dataset
    ):
        # three rows: the first is entirely clean, the second and third each carry their
        # own fault on the child side only — the parent side (site, parent heat flow)
        # has no fault on any row at all.
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)

        row2 = dict(ROW)
        row2["ID_parent"] = "2"
        row2["ID"] = "2"
        row2["name"] = "Test Site Beta"
        row2["lat_NS"] = "50.0"
        row2["long_EW"] = "8.0"
        row2["qc"] = "not-a-number"

        row3 = dict(ROW)
        row3["ID_parent"] = "3"
        row3["ID"] = "3"
        row3["name"] = "Test Site Gamma"
        row3["lat_NS"] = "52.0"
        row3["long_EW"] = "9.0"
        row3["qc_uncertainty"] = "also-not-a-number"

        outcome = import_ghfdb_template(make_dataset(row1, row2, row3), dataset)

        assert outcome.has_errors()
        assert outcome.child.has_validation_errors()
        rows_with_faults = {invalid.number for invalid in outcome.child.invalid_rows}
        assert rows_with_faults == {2, 3}, outcome.child.invalid_rows
        columns_with_faults = {
            column
            for invalid in outcome.child.invalid_rows
            for column in invalid.field_specific_errors
        }
        assert columns_with_faults == {"value", "uncertainty"}, (
            outcome.child.invalid_rows
        )

        assert not HeatFlowSite.objects.exists()
        assert not ParentHeatFlow.objects.exists()
        assert not HeatFlow.objects.exists()

    def test_a_clean_file_reports_nothing_and_every_row_lands(self, dataset):
        # Three rows, no fault anywhere: nothing is reported, and the count of every
        # kind of record this file describes matches the row count exactly, not merely
        # "something exists".
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)

        row2 = dict(ROW)
        row2["ID_parent"] = "2"
        row2["ID"] = "2"
        row2["name"] = "Test Site Beta"
        row2["lat_NS"] = "50.0"
        row2["long_EW"] = "8.0"

        row3 = dict(ROW)
        row3["ID_parent"] = "3"
        row3["ID"] = "3"
        row3["name"] = "Test Site Gamma"
        row3["lat_NS"] = "52.0"
        row3["long_EW"] = "9.0"

        outcome = import_ghfdb_template(make_dataset(row1, row2, row3), dataset)

        assert not outcome.has_errors(), (
            outcome.parent.invalid_rows,
            outcome.child.invalid_rows,
        )
        assert HeatFlowSite.objects.count() == 3
        assert ParentHeatFlow.objects.count() == 3
        assert HeatFlow.objects.count() == 3

    def test_an_empty_mandatory_model_field_names_its_row_and_column_and_refuses_the_file(
        self, dataset
    ):
        # FS-009 Behaviour, "Faults", ADR 0012's fourth fault type: a row leaving a
        # mandatory model field empty.
        from django.utils.translation import gettext as _
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row1["q"] = ""

        outcome = import_ghfdb_template(make_dataset(row1), dataset)

        assert outcome.has_errors()
        assert outcome.parent.has_validation_errors()
        (invalid,) = outcome.parent.invalid_rows
        assert invalid.number == 1
        assert "value" in invalid.field_specific_errors
        assert invalid.field_specific_errors["value"] == [
            _("This field cannot be null.")
        ]

        assert not HeatFlowSite.objects.exists()
        assert not ParentHeatFlow.objects.exists()
        assert not HeatFlow.objects.exists()

    def test_a_named_row_without_its_coordinate_pair_names_its_row_and_refuses_the_file(
        self, dataset
    ):
        # A site is its coordinates (ADR 0006), so a row that names a site but leaves
        # the coordinate pair empty has nowhere to put it: the fault names the row and
        # the empty columns, and the file is refused.
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row1["lat_NS"] = ""
        row1["long_EW"] = ""

        outcome = import_ghfdb_template(make_dataset(row1), dataset)

        assert outcome.has_errors()
        row_number, errors = outcome.parent.row_errors()[0]
        assert row_number == 1
        message = str(errors[0].error)
        assert "lat_NS" in message
        assert "long_EW" in message

        assert not HeatFlowSite.objects.exists()
        assert not ParentHeatFlow.objects.exists()
        assert not HeatFlow.objects.exists()

    def test_a_row_missing_only_its_latitude_is_refused_too(self, dataset):
        from heat_flow.models import HeatFlowSite

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row1["lat_NS"] = ""

        outcome = import_ghfdb_template(make_dataset(row1), dataset)

        assert outcome.has_errors()
        assert "lat_NS" in str(outcome.parent.row_errors()[0][1][0].error)
        assert not HeatFlowSite.objects.exists()


@pytest.mark.django_db
class TestCoordinatesOutOfRange:
    # #250: a coordinate outside -90 to 90 or -180 to 180 names no place on Earth, so
    # the row is refused rather than stored as a site.

    @pytest.mark.parametrize(
        ("column", "value"),
        [("lat_NS", "91.5"), ("lat_NS", "-90.00001"), ("long_EW", "200")],
    )
    def test_a_coordinate_out_of_range_names_its_row_and_column_and_refuses_the_file(
        self, dataset, column, value
    ):
        from heat_flow.models import HeatFlowSite

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row1[column] = value

        outcome = import_ghfdb_template(make_dataset(row1), dataset)

        assert outcome.has_errors()
        row_number, errors = outcome.parent.row_errors()[0]
        assert row_number == 1
        message = str(errors[0].error)
        assert column in message
        assert value in message
        assert not HeatFlowSite.objects.exists()

    def test_coordinates_on_the_limits_are_accepted(self, dataset):
        from heat_flow.models import HeatFlowSite

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row1["lat_NS"] = "-90"
        row1["long_EW"] = "180"

        outcome = import_ghfdb_template(make_dataset(row1), dataset)

        assert not outcome.has_errors()
        site = HeatFlowSite.objects.get()
        assert (site.location.y, site.location.x) == (-90, 180)


@pytest.mark.django_db
class TestCoordinatesRoundTrip:
    # A site's coordinates are published as they were imported, to five decimal places.

    def test_exported_coordinates_are_the_imported_ones(self, dataset):
        from decimal import Decimal

        from project.ghfdb.importers import import_ghfdb_template
        from project.ghfdb.models import GHFDBChild, GHFDBParent

        row1 = dict(ROW)
        row1["lat_NS"] = "-33.86882"
        row1["long_EW"] = "151.20930"

        assert not import_ghfdb_template(make_dataset(row1), dataset).has_errors()

        child = GHFDBChild.objects.as_ghfdb_flat().get()
        parent = GHFDBParent.objects.as_ghfdb_flat().get()
        for exported in (child, parent):
            assert exported.lat_NS == Decimal("-33.86882")
            assert exported.long_EW == Decimal("151.20930")

    def test_importing_the_same_coordinates_again_finds_the_same_site(self, dataset):
        from heat_flow.models import HeatFlowSite

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row1["lat_NS"] = "-33.86882"
        row1["long_EW"] = "151.20930"
        row2 = dict(row1)
        row2["ID_parent"] = ""
        row2["ID"] = "2"

        assert not import_ghfdb_template(make_dataset(row1), dataset).has_errors()
        assert not import_ghfdb_template(make_dataset(row2), dataset).has_errors()

        assert HeatFlowSite.objects.count() == 1


@pytest.mark.django_db
class TestControlledVocabularyDecides:
    # FS-009 US-7/#204: the portal's own concepts decide what a controlled- vocabulary
    # column accepts, not the template's own vocabulary sheet.

    def test_an_unrecognised_vocabulary_value_names_row_column_and_value_and_refuses_the_file(
        self, dataset
    ):
        # A single-valued controlled-vocabulary column (``environment``) carrying a
        # value the portal holds no concept for refuses the whole file, and the fault
        # names the row, the column and the unrecognised value.
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row1["environment"] = "not_a_real_value"

        outcome = import_ghfdb_template(make_dataset(row1), dataset)

        assert outcome.has_errors()
        row_number, errors = outcome.parent.row_errors()[0]
        assert row_number == 1
        message = str(errors[0].error)
        assert "environment" in message
        assert "not_a_real_value" in message

        assert not HeatFlowSite.objects.exists()
        assert not ParentHeatFlow.objects.exists()
        assert not HeatFlow.objects.exists()

    def test_an_unrecognised_value_in_a_many_valued_column_refuses_the_file(
        self, dataset
    ):
        # T028b — the rule holds through the many-valued path too.
        from heat_flow.models import (
            HeatFlow,
            HeatFlowSite,
            IntervalConductivity,
            ParentHeatFlow,
        )

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row1["tc_mean"] = "2.5"
        row1["tc_method"] = "not_a_real_method"

        outcome = import_ghfdb_template(make_dataset(row1), dataset)

        assert outcome.has_errors()
        row_number, errors = outcome.child.row_errors()[0]
        assert row_number == 1
        message = str(errors[0].error)
        assert "tc_method" in message
        assert "not_a_real_method" in message

        assert not HeatFlowSite.objects.exists()
        assert not ParentHeatFlow.objects.exists()
        assert not HeatFlow.objects.exists()
        assert not IntervalConductivity.objects.exists()

    def test_a_bottom_temperature_method_of_surface_is_refused(self, dataset):
        from heat_flow.models import HeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row1["T_grad_mean"] = 25
        row1["T_method_bottom"] = "surface"

        outcome = import_ghfdb_template(make_dataset(row1), dataset)

        assert outcome.has_errors()
        assert "T_method_bottom" in str(outcome.child.row_errors()[0][1][0].error)
        assert not HeatFlow.objects.exists()

    def test_an_unrecognised_q_method_value_names_its_column(self, dataset):
        # ``q_method`` is set in ``after_save_instance`` by a direct
        # ``MultiConceptWidget.clean()`` call rather than through ``set_m2m_relations``.
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row1["q_method"] = "not_a_real_method"

        outcome = import_ghfdb_template(make_dataset(row1), dataset)

        assert outcome.has_errors()
        row_number, errors = outcome.child.row_errors()[0]
        assert row_number == 1
        message = str(errors[0].error)
        assert "q_method" in message
        assert "not_a_real_method" in message

        assert not HeatFlowSite.objects.exists()
        assert not ParentHeatFlow.objects.exists()
        assert not HeatFlow.objects.exists()

    def test_a_value_the_templates_sheet_lists_but_the_portal_does_not_hold_is_still_refused(
        self, dataset, official_upload_template_workbook
    ):
        # FS-009 US-7, stated backwards on purpose: a value straight from the official
        # template's own 'controlled vocabulary' sheet — the sheet lists it, the portal
        # holds no concept for it — still refuses the file.
        from heat_flow import vocabularies
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template
        from project.ghfdb.resources.widgets import normalize_vocab_token

        ws = official_upload_template_workbook["controlled vocabulary"]
        rows = list(ws.iter_rows(values_only=True))
        header = rows[0]
        idx = header.index("Thermal conductivity pT assumed function")
        # Every value the official sheet lists now names a concept, by its label or by
        # an alternative label, so the sheet is given one more function, as a later
        # template might list one the vocabulary does not hold yet.
        ws.cell(row=len(rows) + 1, column=idx + 1, value="T - Nobody (2099)")
        rows = list(ws.iter_rows(values_only=True))
        sheet_values = {
            normalize_vocab_token(cell) for cell in (r[idx] for r in rows[2:]) if cell
        }
        # Every name the portal resolves to a concept: label, identifier, hidden and
        # alternative label.
        portal_labels = set(vocabularies.lookup(vocabularies.CONDUCTIVITY_PT_FUNCTION))
        only_on_sheet = sorted(sheet_values - portal_labels)
        assert only_on_sheet, (
            "expected the template's vocabulary sheet to list at least "
            "one value the portal holds no concept for"
        )
        value = only_on_sheet[0]

        row1 = dict(ROW)
        row1["tc_mean"] = 2.5
        row1["tc_pT_function"] = value

        outcome = import_ghfdb_template(make_dataset(row1), dataset)

        assert outcome.has_errors()
        assert not HeatFlowSite.objects.exists()
        assert not ParentHeatFlow.objects.exists()
        assert not HeatFlow.objects.exists()

    def test_a_value_the_portal_holds_but_the_templates_sheet_does_not_list_is_accepted(
        self, dataset, official_upload_template_workbook
    ):
        # The other half of FS-009 US-7: a value the portal holds a concept
        # for, which the template's own sheet does not list, is accepted and the row
        # lands. The value is read from the real fixture's sheet.
        from heat_flow import vocabularies
        from heat_flow.models import HeatFlow

        from project.ghfdb.importers import import_ghfdb_template
        from project.ghfdb.resources.widgets import normalize_vocab_token

        ws = official_upload_template_workbook["controlled vocabulary"]
        rows = list(ws.iter_rows(values_only=True))
        header = rows[0]
        idx = header.index("Heat-flow method")
        sheet_values = {
            normalize_vocab_token(cell) for cell in (r[idx] for r in rows[2:]) if cell
        }
        portal_labels = {
            concept.display_label().lower()
            for concept in vocabularies.concepts(vocabularies.HEAT_FLOW_METHOD)
        }
        only_in_portal = sorted(portal_labels - sheet_values)
        assert only_in_portal, (
            "expected the portal to hold at least one concept the "
            "template's vocabulary sheet does not list"
        )
        value = only_in_portal[0]

        row1 = dict(ROW)
        row1["q_method"] = value

        outcome = import_ghfdb_template(make_dataset(row1), dataset)

        assert not outcome.has_errors(), (
            outcome.parent.invalid_rows,
            outcome.child.invalid_rows,
        )
        child = HeatFlow.objects.get(ghfdb_id=1)
        assert value in {
            concept.display_label().lower() for concept in child.method.all()
        }

    def test_the_import_never_opens_the_controlled_vocabulary_sheet(self, dataset):
        # Proven by sheet name, not by hoping: wraps the real
        # ``openpyxl.load_workbook()`` call the reader makes while importing the real
        # template fixture, and records every sheet name reached through
        from unittest import mock

        import openpyxl

        from project.ghfdb.importers import import_ghfdb_template

        accessed_sheets = []
        real_load_workbook = openpyxl.load_workbook

        class _TrackingWorkbook:
            def __init__(self, wb):
                self._wb = wb

            def __getitem__(self, name):
                accessed_sheets.append(name)
                return self._wb[name]

            def __getattr__(self, name):
                return getattr(self._wb, name)

        def _tracking_load_workbook(*args, **kwargs):
            return _TrackingWorkbook(real_load_workbook(*args, **kwargs))

        xlsx_bytes = _corrected_official_template_bytes()

        with mock.patch("openpyxl.load_workbook", side_effect=_tracking_load_workbook):
            import_ghfdb_template(xlsx_bytes, dataset)

        assert "data list" in accessed_sheets
        assert "controlled vocabulary" not in accessed_sheets


@pytest.mark.django_db
class TestGHFDBTemplateRepeatImport:
    # FS-009 US-8: re-importing a file the dataset already holds updates what is
    # there instead of duplicating it.

    def test_reimporting_an_unchanged_file_leaves_counts_identical(self, dataset):
        # FS-009 US-8: the same file imported twice produces the same number of sites
        # and determinations both times, not double the second time.
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row = {k: v for k, v in ROW.items() if k not in ("ID", "ID_parent")}
        ds = make_dataset(row)

        first = import_ghfdb_template(ds, dataset)
        assert not first.has_errors(), (
            first.parent.invalid_rows,
            first.child.invalid_rows,
        )
        assert HeatFlowSite.objects.count() == 1
        assert ParentHeatFlow.objects.count() == 1
        assert HeatFlow.objects.count() == 1

        second = import_ghfdb_template(make_dataset(row), dataset)
        assert not second.has_errors(), (
            second.parent.invalid_rows,
            second.child.invalid_rows,
        )
        assert HeatFlowSite.objects.count() == 1
        assert ParentHeatFlow.objects.count() == 1
        assert HeatFlow.objects.count() == 1

    def test_the_second_import_matches_the_existing_site_and_parent_rather_than_inserting(
        self, dataset
    ):
        # The parent pass's coordinate fallback must resolve to the same
        # ``HeatFlowSite``/``ParentHeatFlow`` the first import created.
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row = {k: v for k, v in ROW.items() if k not in ("ID", "ID_parent")}

        import_ghfdb_template(make_dataset(row), dataset)
        site_before = HeatFlowSite.objects.get()
        parent_before = ParentHeatFlow.objects.get()
        child_before = HeatFlow.objects.get()

        second = import_ghfdb_template(make_dataset(row), dataset)
        assert not second.has_errors(), (
            second.parent.invalid_rows,
            second.child.invalid_rows,
        )

        site_after = HeatFlowSite.objects.get()
        parent_after = ParentHeatFlow.objects.get()
        child_after = HeatFlow.objects.get()

        assert site_after.pk == site_before.pk
        assert parent_after.pk == parent_before.pk
        assert child_after.pk == child_before.pk
        assert child_after.parent_id == parent_after.pk

    def test_a_changed_depth_interval_updates_the_determination_in_place(self, dataset):
        # DR-003: ``q_top``/``q_bottom`` are ingredients of the child's natural key
        # (``_child_natural_key``, child.py).
        from heat_flow.models import HeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row = {k: v for k, v in ROW.items() if k not in ("ID", "ID_parent")}

        first = import_ghfdb_template(make_dataset(row), dataset)
        assert not first.has_errors(), (
            first.parent.invalid_rows,
            first.child.invalid_rows,
        )
        child_before = HeatFlow.objects.get()

        corrected = dict(row)
        corrected["q_top"] = "100"
        corrected["q_bottom"] = "600"

        second = import_ghfdb_template(make_dataset(corrected), dataset)
        assert not second.has_errors(), (
            second.parent.invalid_rows,
            second.child.invalid_rows,
        )

        assert HeatFlow.objects.count() == 1
        child_after = HeatFlow.objects.get()
        assert child_after.pk == child_before.pk
        assert float(child_after.sample.top.magnitude) == pytest.approx(100.0)
        assert float(child_after.sample.bottom.magnitude) == pytest.approx(600.0)

    def test_two_distinct_determinations_at_one_site_stay_distinct_across_reimport(
        self, dataset
    ):
        # the match strategy that lets a depth correction update in place must not also
        # merge two rows that are genuinely separate determinations at the same site and
        # publication reference — they differ only by depth interval.
        from heat_flow.models import HeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row_a = {k: v for k, v in ROW.items() if k not in ("ID", "ID_parent")}
        row_b = dict(row_a)
        row_b["q_top"] = "500"
        row_b["q_bottom"] = "1000"

        first = import_ghfdb_template(make_dataset(row_a, row_b), dataset)
        assert not first.has_errors(), (
            first.parent.invalid_rows,
            first.child.invalid_rows,
        )
        assert HeatFlow.objects.count() == 2
        tops_before = sorted(
            float(c.sample.top.magnitude) for c in HeatFlow.objects.all()
        )
        assert tops_before == [0.0, 500.0]

        second = import_ghfdb_template(make_dataset(row_a, row_b), dataset)
        assert not second.has_errors(), (
            second.parent.invalid_rows,
            second.child.invalid_rows,
        )
        assert HeatFlow.objects.count() == 2
        tops_after = sorted(
            float(c.sample.top.magnitude) for c in HeatFlow.objects.all()
        )
        assert tops_after == [0.0, 500.0]


@pytest.mark.django_db
class TestARowInTheShapeARealSubmissionCarries:
    # One row per cell shape taken from the assessment team's completed templates,
    # driven through the entry point end to end. The values are transcribed from files
    # the team produced; no submitted spreadsheet is stored in the repository.

    def test_a_row_of_template_supplied_values_lands(self, dataset):
        # Bracketed vocabulary tokens, a numeric site name, a lithology named by its key
        # and an unspecified acquisition date, together.
        from heat_flow.models import HeatFlow, HeatFlowSite

        from project.ghfdb.importers import import_ghfdb_template

        row = {
            **ROW,
            "name": 3,
            "environment": "[Onshore (continental)]",
            "explo_method": "[Drilling]",
            "explo_purpose": "[Geothermal]",
            "corr_HP_flag": "[No]",
            "relevant_child": "[Yes]",
            "geo_lithology": "alkali_feldspar_granite;andesite",
            "geo_stratigraphy": "CambrianSeries2",
            "q_date": " [unspecified]",
            "tc_mean": "2.5",
            "tc_saturation": "[unspecified]",
        }

        outcome = import_ghfdb_template(make_dataset(row), dataset)

        assert not outcome.has_errors(), (
            outcome.parent.base_errors,
            outcome.parent.invalid_rows,
            outcome.child.base_errors,
            outcome.child.invalid_rows,
        )
        site = HeatFlowSite.objects.get()
        assert site.name == "3"
        child = HeatFlow.objects.get()
        assert child.date_acquired is None
        assert sorted(identifier(c) for c in child.sample.lithology.all()) == [
            "alkali_feldspar_granite",
            "andesite",
        ]
        assert [identifier(c) for c in child.sample.age.all()] == ["CambrianSeries2"]

    def test_an_acquisition_date_with_an_unpadded_month_is_refused_on_its_row(
        self, dataset
    ):
        from heat_flow.models import HeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        outcome = import_ghfdb_template(
            make_dataset({**ROW, "q_date": "1979-6"}), dataset
        )

        assert outcome.has_errors()
        assert not HeatFlow.objects.exists()

    def test_a_misspelled_lithology_still_refuses_the_file(self, dataset):
        # ``Aluvium`` appears in a submitted file and in no vocabulary. Reading keys as
        # well as labels widens what the portal accepts; it must not stop the portal
        # reporting a value nothing resolves.
        from heat_flow.models import HeatFlowSite

        from project.ghfdb.importers import import_ghfdb_template

        outcome = import_ghfdb_template(
            make_dataset({**ROW, "geo_lithology": "Aluvium"}), dataset
        )

        assert outcome.has_errors()
        messages = [
            str(error.error) for row in outcome.child.error_rows for error in row.errors
        ]
        assert any("Aluvium" in message for message in messages), messages
        assert not HeatFlowSite.objects.exists()


@pytest.mark.django_db
class TestCheckOnlyMode:
    # The checking mode both passes run for real inside the outer transaction, then the
    # transaction is always rolled back (FS-009 US-9).

    def test_a_clean_multi_site_file_reports_no_failures_and_writes_nothing(
        self, dataset
    ):
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)

        row2 = dict(ROW)
        row2["ID_parent"] = "2"
        row2["ID"] = "2"
        row2["name"] = "Test Site Beta"
        row2["lat_NS"] = "50.0"
        row2["long_EW"] = "8.0"

        outcome = import_ghfdb_template(
            make_dataset(row1, row2), dataset, check_only=True
        )

        assert not outcome.has_errors(), (
            outcome.parent.invalid_rows,
            outcome.child.invalid_rows,
        )
        assert not HeatFlowSite.objects.exists()
        assert not ParentHeatFlow.objects.exists()
        assert not HeatFlow.objects.exists()

    def test_a_clean_multi_site_file_reports_what_would_have_been_created(
        self, dataset
    ):
        # FS-009 US-10 scenario 1: the report still names what would have been written,
        # even though nothing was.
        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)

        row2 = dict(ROW)
        row2["ID_parent"] = "2"
        row2["ID"] = "2"
        row2["name"] = "Test Site Beta"
        row2["lat_NS"] = "50.0"
        row2["long_EW"] = "8.0"

        outcome = import_ghfdb_template(
            make_dataset(row1, row2), dataset, check_only=True
        )

        assert len(outcome.parent.rows) == 2
        assert all(row.is_new() for row in outcome.parent.rows)
        assert len(outcome.child.rows) == 2
        assert all(row.is_new() for row in outcome.child.rows)

    def test_a_failing_file_still_reports_its_faults_and_writes_nothing(self, dataset):
        # The checking mode must not hide a real fault — a file that would be refused on
        # confirmation is refused here too.
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        row1 = dict(ROW)
        row1["environment"] = "not_a_real_value"

        outcome = import_ghfdb_template(make_dataset(row1), dataset, check_only=True)

        assert outcome.has_errors()
        assert not HeatFlowSite.objects.exists()
        assert not ParentHeatFlow.objects.exists()
        assert not HeatFlow.objects.exists()

    def test_neither_pass_is_ever_called_with_dry_run_true(self, dataset):
        # The one mistake this brief exists to prevent. Spies on both resources' real
        # ``import_data`` rather than asserting on written rows, so a regression is
        # caught even if it happened to leave the right rows behind.
        from unittest import mock

        from import_export.resources import ModelResource

        from project.ghfdb.importers import import_ghfdb_template

        original = ModelResource.import_data
        seen_dry_run = []

        def spy(self, *args, **kwargs):
            seen_dry_run.append(kwargs.get("dry_run"))
            return original(self, *args, **kwargs)

        with mock.patch.object(ModelResource, "import_data", spy):
            import_ghfdb_template(make_dataset(ROW), dataset, check_only=True)

        assert seen_dry_run == [False, False], seen_dry_run

    def test_check_only_defaults_to_false(self, dataset):
        # The existing callers are unaffected (FS-009 US-9).
        from heat_flow.models import HeatFlow, HeatFlowSite, ParentHeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        outcome = import_ghfdb_template(make_dataset(ROW), dataset)

        assert not outcome.has_errors()
        assert HeatFlowSite.objects.exists()
        assert ParentHeatFlow.objects.exists()
        assert HeatFlow.objects.exists()


SCORED_ROW = {
    **ROW,
    "explo_method": "[Drilling]",
    "T_grad_mean": "25.0",
    "T_number": "10",
    "tc_mean": "2.5",
    "tc_number": "30",
    "corr_S_flag": "Yes",
}


def second_site_row():
    return {
        **SCORED_ROW,
        "ID_parent": "2",
        "ID": "2",
        "name": "Test Site Beta",
        "lat_NS": "50.0",
        "long_EW": "8.0",
    }


@pytest.mark.django_db
class TestAnImportScoresWhatItWrote:
    # FS-002 US-4 scenario 6 and US-6 scenario 3: scores are calculated once, when the
    # import ends.

    def test_every_record_the_file_wrote_carries_its_scores(self, dataset):
        from heat_flow.models import (
            HeatFlow,
            IntervalConductivity,
            ParentHeatFlow,
            ThermalGradient,
        )

        from project.ghfdb.importers import import_ghfdb_template
        from tests.test_heat_flow.test_signals import StoredScores

        outcome = import_ghfdb_template(
            make_dataset(SCORED_ROW, second_site_row()), dataset
        )

        assert not outcome.has_errors()
        for model in (ThermalGradient, IntervalConductivity, HeatFlow, ParentHeatFlow):
            records = list(model.objects.all())
            assert records
            assert {record.quality_scheme for record in records} == {"hfqa_tool 0.2"}
        child = HeatFlow.objects.get(ghfdb_id=1)
        assert child.quality.endswith(".S------")
        assert child.T_score is not None
        assert StoredScores.differing() == []

    def test_each_record_is_refreshed_once_not_once_per_save(self, dataset):
        from project.ghfdb.importers import import_ghfdb_template
        from tests.test_heat_flow.test_signals import RefreshSpy

        with RefreshSpy() as spy:
            import_ghfdb_template(make_dataset(SCORED_ROW, second_site_row()), dataset)

        assert spy.calls
        assert len(spy.calls) == len(set(spy.calls))

    def test_a_check_leaves_nothing_stored_and_the_next_import_is_scored(self, dataset):
        from heat_flow.models import HeatFlow

        from project.ghfdb.importers import import_ghfdb_template
        from tests.test_heat_flow.test_signals import StoredScores

        import_ghfdb_template(make_dataset(SCORED_ROW), dataset, check_only=True)
        assert not HeatFlow.objects.exists()

        import_ghfdb_template(make_dataset(SCORED_ROW), dataset)

        assert HeatFlow.objects.get().quality_scheme == "hfqa_tool 0.2"
        assert StoredScores.differing() == []

    def test_a_dry_run_of_the_child_resource_leaves_nothing_stored(self, dataset):
        from heat_flow.models import HeatFlow

        from project.ghfdb.importers import import_ghfdb_template
        from project.ghfdb.resources import GHFDBChildImportResource

        import_ghfdb_template(make_dataset(ROW), dataset)
        HeatFlow.objects.all().delete()

        result = GHFDBChildImportResource().import_data(
            make_dataset(SCORED_ROW), dry_run=True, fairdm_dataset=dataset
        )

        assert not result.has_errors()
        assert not HeatFlow.objects.exists()

    def test_a_failed_import_leaves_recalculation_switched_on(self, dataset):
        from heat_flow.models import ThermalGradient

        from project.ghfdb.resources import GHFDBChildImportResource
        from tests.factories import ThermalGradientFactory

        resource = GHFDBChildImportResource()
        with pytest.raises(Exception):  # noqa: B017 - any fault in the file
            resource.import_data(
                make_dataset({**SCORED_ROW, "qc": "not a number"}),
                dry_run=False,
                raise_errors=True,
                fairdm_dataset=dataset,
            )

        # The resource is still alive here, so nothing but the import itself can have
        # switched recalculation back on.
        gradient = ThermalGradientFactory()
        assert (
            ThermalGradient.objects.get(pk=gradient.pk).quality_scheme
            == "hfqa_tool 0.2"
        )
        assert resource

    def test_a_quality_code_in_the_file_is_still_refused(self, dataset):
        # ADR 0004: the portal calculates the code, so a file cannot supply one.
        from heat_flow.models import HeatFlow

        from project.ghfdb.importers import import_ghfdb_template

        with pytest.raises(ValueError) as excinfo:
            import_ghfdb_template(
                make_dataset({**SCORED_ROW, "quality_child": "U1.M1.-------"}),
                dataset,
            )

        assert "quality_child" in str(excinfo.value)
        assert not HeatFlow.objects.exists()
