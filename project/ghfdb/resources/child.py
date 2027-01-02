"""GHFDB child-level import resource (HeatFlow + related measurements).

Implements GHFDBChildImportResource which reads the GHFDB XLSX spreadsheet
and creates/updates child-level records:
  - HeatFlowInterval (depth interval)
  - HeatFlow (child measurement)
  - ThermalGradient (optional, sentinel: T_grad_mean)
  - IntervalConductivity (optional, sentinel: tc_mean)
  - ProbeMetadata (optional, created in after_save_instance)
  - HeatFlowCorrection x 9 (created in after_save_instance via CORRECTION_COL_MAP)

Upsert key: HeatFlow.ghfdb_id <- spreadsheet column ID. A row without an ID is
matched by a natural key built from its site location, its publication
reference and its position in the file (see ``_child_natural_key``).

References:
    - Fuchs et al. (2021). A new database structure for the IHFC Global Heat
      Flow Database. Earth System Science Data.
    - Fuchs et al. (2023). The Global Heat Flow Database: Update 2023.
"""

from contextlib import ExitStack

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from heat_flow import vocabularies
from heat_flow.models import (
    HeatFlow,
    HeatFlowCorrection,
    HeatFlowSite,
    ParentHeatFlow,
)
from heat_flow.signals import Recalculation
from heat_flow.vocabularies import (
    UNSPECIFIED,
    identifier,
    lookup,
    normalize_vocab_token,
)
from import_export import fields, widgets
from import_export.resources import ModelResource
from import_export.widgets import ForeignKeyWidget

from ..constants import CORRECTION_COL_MAP, GHFDB_COLUMN_ORDER
from .validation import ExcludeFieldsSetAfterValidation
from .widgets import (
    AcquisitionDateWidget,
    ConductivityWidget,
    GradientWidget,
    IntervalWidget,
    MultiConceptWidget,
    QuantityWidget,
    YesNoWidget,
    is_blank_cell,
)


class GHFDBChildImportResource(ExcludeFieldsSetAfterValidation, ModelResource):
    """Import resource for GHFDB child-level data.

    Processes all child columns from the GHFDB spreadsheet and upserts
    ``HeatFlow`` records keyed on ``ID``.  Related objects (HeatFlowInterval,
    ThermalGradient, IntervalConductivity, HeatFlowCorrection, ProbeMetadata)
    are created or updated in ``before_save_instance`` / ``after_save_instance``.
    """

    ghfdb_id = fields.Field(
        attribute="ghfdb_id", column_name="ID", widget=widgets.IntegerWidget()
    )
    qc = fields.Field(
        attribute="value",
        column_name="qc",
        widget=QuantityWidget("mW/m^2"),
    )
    qc_uncertainty = fields.Field(
        attribute="uncertainty",
        column_name="qc_uncertainty",
        widget=QuantityWidget("mW/m^2"),
    )
    parent = fields.Field(
        attribute="parent",
        column_name="ID_parent",
        widget=ForeignKeyWidget(ParentHeatFlow, field="ghfdb_id"),
    )
    relevant_child = fields.Field(
        attribute="is_relevant",
        column_name="relevant_child",
        widget=YesNoWidget(),
        default="",
    )
    c_comment = fields.Field(attribute="c_comment", column_name="c_comment", default="")
    expedition = fields.Field(
        attribute="expedition", column_name="expedition", default=""
    )
    surface_temperature = fields.Field(
        attribute="surface_temperature",
        column_name="Surface_temperature",
        widget=QuantityWidget("°C"),
    )
    q_date = fields.Field(
        attribute="date_acquired",
        column_name="q_date",
        widget=AcquisitionDateWidget(),
        default="",
    )

    # Pass-through fields (no attribute) — values extracted from row by hooks/widgets.
    # Declared here so all GHFDB child columns appear in resource.fields for schema coverage.
    # import_field() short-circuits when attribute is None, so these are always no-ops.
    lat_ns = fields.Field(column_name="lat_NS")
    long_ew = fields.Field(column_name="long_EW")
    corr_hp_flag = fields.Field(column_name="corr_HP_flag")
    total_depth_md = fields.Field(column_name="total_depth_MD")
    total_depth_tvd = fields.Field(column_name="total_depth_TVD")
    q_method = fields.Field(column_name="q_method")
    q_top = fields.Field(column_name="q_top")
    q_bottom = fields.Field(column_name="q_bottom")
    probe_penetration = fields.Field(column_name="probe_penetration")
    probe_length = fields.Field(column_name="probe_length")
    probe_tilt = fields.Field(column_name="probe_tilt")
    probe_type = fields.Field(column_name="probe_type")
    publication_reference = fields.Field(column_name="publication_reference")
    data_reference = fields.Field(column_name="data_reference")
    corr_is_flag = fields.Field(column_name="corr_IS_flag")
    corr_t_flag = fields.Field(column_name="corr_T_flag")
    corr_s_flag = fields.Field(column_name="corr_S_flag")
    corr_e_flag = fields.Field(column_name="corr_E_flag")
    corr_topo_flag = fields.Field(column_name="corr_TOPO_flag")
    corr_pal_flag = fields.Field(column_name="corr_PAL_flag")
    corr_sur_flag = fields.Field(column_name="corr_SUR_flag")
    corr_conv_flag = fields.Field(column_name="corr_CONV_flag")
    corr_hr_flag = fields.Field(column_name="corr_HR_flag")
    geo_lithology = fields.Field(column_name="geo_lithology")
    geo_stratigraphy = fields.Field(column_name="geo_stratigraphy")
    t_grad_mean = fields.Field(column_name="T_grad_mean")
    t_grad_uncertainty = fields.Field(column_name="T_grad_uncertainty")
    t_grad_mean_cor = fields.Field(column_name="T_grad_mean_cor")
    t_grad_uncertainty_cor = fields.Field(column_name="T_grad_uncertainty_cor")
    t_method_top = fields.Field(column_name="T_method_top")
    t_method_bottom = fields.Field(column_name="T_method_bottom")
    t_shutin_top = fields.Field(column_name="T_shutin_top")
    t_shutin_bottom = fields.Field(column_name="T_shutin_bottom")
    t_corr_top = fields.Field(column_name="T_corr_top")
    t_corr_bottom = fields.Field(column_name="T_corr_bottom")
    t_number = fields.Field(column_name="T_number")
    t_top_mean = fields.Field(column_name="T_top_mean")
    t_top_uncertainty = fields.Field(column_name="T_top_uncertainty")
    t_bot_mean = fields.Field(column_name="T_bot_mean")
    t_bot_uncertainty = fields.Field(column_name="T_bot_uncertainty")
    tc_mean = fields.Field(column_name="tc_mean")
    tc_uncertainty = fields.Field(column_name="tc_uncertainty")
    tc_source = fields.Field(column_name="tc_source")
    tc_location = fields.Field(column_name="tc_location")
    tc_method = fields.Field(column_name="tc_method")
    tc_saturation = fields.Field(column_name="tc_saturation")
    tc_pT_conditions = fields.Field(column_name="tc_pT_conditions")
    tc_pT_function = fields.Field(column_name="tc_pT_function")
    tc_number = fields.Field(column_name="tc_number")
    tc_strategy = fields.Field(column_name="tc_strategy")
    igsn = fields.Field(column_name="igsn")
    ref_igsn = fields.Field(column_name="Ref_IGSN")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._interval_widget = IntervalWidget()
        self._gradient_widget = GradientWidget()
        self._conductivity_widget = ConductivityWidget()
        self._fairdm_dataset = None
        self._current_row_number = None
        self._igsn_claims: dict[str, int] = {}
        self._status_terms: dict[str, dict] = {}
        self._recalculation = ExitStack()

    # ------------------------------------------------------------------
    # Hooks
    # ------------------------------------------------------------------

    def before_import_row(self, row, **kwargs):
        """Record this row's position in the file.

        ``_child_natural_key`` uses it in place of ``q_top``/``q_bottom``,
        so a no-ID row's identity survives a corrected depth interval.
        ``row_number`` restarts at 1 on every ``import_data()`` call, so a
        repeat import of the same rows in the same order reproduces the
        same key.
        """
        self._current_row_number = kwargs.get("row_number")

    def import_data(self, *args, **kwargs):
        """Import the rows, leaving recalculation switched on whether or not it succeeds.

        Stored scores are not refreshed row by row while the import runs
        (``before_import``), but once, when it ends (``after_import``). A failure that
        skips ``after_import`` leaves the collected refreshes unwritten, and they go
        with the rows the transaction rolls back.

        Args:
            *args: The dataset and the options of the import, passed on unchanged.
            **kwargs: The keyword options of the import, passed on unchanged.
                ``fairdm_dataset`` must be among them.

        Returns:
            The result of the import.
        """
        self._recalculation = ExitStack()
        with self._recalculation:
            return super().import_data(*args, **kwargs)

    def after_import(self, dataset, result, **kwargs):
        """Refresh every score the import touched, once each, inside its transaction."""
        super().after_import(dataset, result, **kwargs)
        self._recalculation.close()

    def before_import(self, dataset, **kwargs):
        """Defer score refreshes, and store the caller's named FairDM dataset.

        FS-009 US-1: the import refuses to guess a dataset. A caller passing an
        already-resolved ``Dataset`` instance as ``fairdm_dataset`` reaches a
        private dataset the same as a public one — there is no lookup here
        to narrow to the default manager in the first place.

        Also clears the IGSN claims recorded during the previous run, so
        two rows sharing an identifier are only ever a conflict within one
        file (see ``_create_igsn_identifier``).
        """
        self._igsn_claims = {}
        self._recalculation.enter_context(Recalculation.deferred())
        fairdm_dataset = kwargs.get("fairdm_dataset")
        if fairdm_dataset is None:
            raise ValueError(
                "GHFDBChildImportResource.import_data() requires a "
                "fairdm_dataset — the import refuses to choose one (FS-009 US-1)."
            )
        self._fairdm_dataset = fairdm_dataset

        # Inject optional ID / ID_parent columns when the upload template omits them.
        # _check_import_id_fields() runs after before_import(), so injecting here
        # ensures header validation passes; before_import_row() fills each cell.
        for col_name in ("ID", "ID_parent"):
            if col_name not in (dataset.headers or []):
                dataset.append_col(["" for _ in range(len(dataset))], header=col_name)

    def get_or_init_instance(self, instance_loader, row):
        """Return (instance, is_create) using natural-key lookup for no-ID child rows."""
        child_id = str(row.get("ID") or "").strip()
        if child_id:
            return super().get_or_init_instance(instance_loader, row)
        # For rows without ID: look up by natural key stored in name field.
        natural_key = self._child_natural_key(row)
        if natural_key:
            try:
                instance = HeatFlow.objects.get(name=natural_key)
            except HeatFlow.DoesNotExist:
                pass
            else:
                return instance, False
        return self.init_instance(row), True

    def get_user_visible_fields(self):
        """Return fields in GHFDB_COLUMN_ORDER so the confirm-page diff follows the template."""
        visible = super().get_user_visible_fields()
        order = {col.lower(): i for i, col in enumerate(GHFDB_COLUMN_ORDER)}
        return sorted(
            visible,
            key=lambda f: order.get(f.column_name.lower(), len(GHFDB_COLUMN_ORDER)),
        )

    def before_save_instance(self, instance, row, **kwargs):
        """Save the HeatFlowInterval and optional sub-measurements.

        Links them to the HeatFlow instance.
        """
        if not instance.dataset_id:
            instance.dataset = self._fairdm_dataset

        # Resolve parent FK via location when ID_parent is absent (ForeignKeyWidget returned None).
        if instance.parent is None and not str(row.get("ID_parent") or "").strip():
            instance.parent = self._resolve_parent_by_location(row)

        # name is a required CharField with no default, so leaving it unset
        # would silently save as "" rather than fail (#206).
        ghfdb_id = str(row.get("ID") or "").strip()
        if ghfdb_id:
            instance.name = ghfdb_id
        else:
            natural_key = self._child_natural_key(row)
            if natural_key:
                instance.name = natural_key

        parent_hf = instance.parent
        heat_flow_site = parent_hf.site if parent_hf else None

        interval = self._build_interval(row, heat_flow_site)
        instance.sample = interval

        gradient = self._build_gradient(row, interval)
        instance.thermal_gradient = gradient

        conductivity = self._build_conductivity(row, interval)
        instance.thermal_conductivity = conductivity

    def after_save_instance(self, instance, row, **kwargs):
        """Create HeatFlowCorrection + ProbeMetadata; set interval M2M fields."""
        self._create_corrections(instance, row)
        self._create_probe_metadata(instance, row)
        self._create_igsn_identifier(instance, row)

        # Apply M2M relations to sub-measurements
        interval = instance.sample
        if interval and interval.pk:
            self._interval_widget.set_m2m_relations(interval)
            if instance.thermal_gradient and instance.thermal_gradient.pk:
                self._gradient_widget.set_m2m_relations(instance.thermal_gradient)
            if instance.thermal_conductivity and instance.thermal_conductivity.pk:
                self._conductivity_widget.set_m2m_relations(
                    instance.thermal_conductivity
                )

        # HeatFlow M2M: q_method
        from heat_flow import vocabularies

        q_method_raw = row.get("q_method", "")
        if q_method_raw:
            widget = MultiConceptWidget(vocabularies.HEAT_FLOW_METHOD)
            qs = widget.clean(q_method_raw, row=row, column="q_method")
            if qs is not None:
                instance.method.set(qs)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _build_interval(self, row, heat_flow_site):
        """Create and save the HeatFlowInterval for this child row."""
        from heat_flow.models import HeatFlowInterval

        # Re-use stored widget to ensure _last_row is available for set_m2m_relations
        interval_unsaved = self._interval_widget.clean(None, row=row)
        if interval_unsaved is None:
            interval_unsaved = HeatFlowInterval()

        interval_unsaved.dataset = self._fairdm_dataset
        interval_unsaved.site = heat_flow_site
        interval_unsaved.save()
        return interval_unsaved

    def _build_gradient(self, row, interval):
        """Create and save a ThermalGradient if T_grad_mean is non-empty."""
        gradient = self._gradient_widget.clean(row.get("T_grad_mean"), row=row)
        if gradient is None:
            return None
        gradient.dataset = self._fairdm_dataset
        gradient.sample = interval
        gradient.save()
        return gradient

    def _build_conductivity(self, row, interval):
        """Create and save an IntervalConductivity if tc_mean is non-empty."""
        conductivity = self._conductivity_widget.clean(row.get("tc_mean"), row=row)
        if conductivity is None:
            return None
        conductivity.dataset = self._fairdm_dataset
        conductivity.sample = interval
        conductivity.save()
        return conductivity

    def _create_corrections(self, instance, row):
        """Create/update all 9 HeatFlowCorrection records for this HeatFlow."""
        for col_name, correction_type in CORRECTION_COL_MAP.items():
            raw = row.get(col_name, "")
            status = self._parse_correction_status(raw, correction_type)
            HeatFlowCorrection.objects.update_or_create(
                heat_flow=instance,
                correction_type=correction_type,
                defaults={"status": status},
            )

    def _parse_correction_status(self, raw: str, correction_type: str) -> str:
        """Map a raw correction flag value to a status of the flag's own collection.

        Args:
            raw: The cell: a status identifier, a yes shorthand or a published status
                label such as ``[Present and corrected]``.
            correction_type: The correction the cell belongs to.

        Returns:
            The status identifier. A status the flag's collection does not hold, and any
            cell that matches nothing, give an empty status.
        """
        if not raw:
            return ""
        if correction_type not in self._status_terms:
            self._status_terms[correction_type] = lookup(
                vocabularies.HEAT_FLOW_CORRECTION,
                HeatFlowCorrection.status_collection(correction_type),
            )
        token = (
            HeatFlowCorrection.StatusChoices.PRESENT_CORRECTED.value
            if raw.lower() in ("yes", "1", "true")
            else normalize_vocab_token(raw)
        )
        concept = self._status_terms[correction_type].get(token)
        if concept is None or identifier(concept) == UNSPECIFIED:
            return ""
        return identifier(concept)

    def _create_probe_metadata(self, instance, row):
        """Create or update ProbeMetadata when any probe column holds a value.

        A penetration, length or tilt that is not a number, or a probe type
        that is not a term of the vocabulary, refuses the row naming the
        column.
        """
        from heat_flow import vocabularies
        from heat_flow.models import ProbeMetadata

        columns = ("probe_penetration", "probe_length", "probe_tilt", "probe_type")
        if not any(str(row.get(column) or "").strip() for column in columns):
            return

        quantities = {}
        for field, column, unit in (
            ("penetration", "probe_penetration", "m"),
            ("length", "probe_length", "m"),
            ("tilt", "probe_tilt", "°"),
        ):
            try:
                quantities[field] = QuantityWidget(unit).clean(row.get(column))
            except ValueError as error:
                raise ValueError(f"Column '{column}': {error}") from error

        probe_types = MultiConceptWidget(vocabularies.PROBE_TYPE).clean(
            row.get("probe_type"), row=row, column="probe_type"
        )
        metadata = ProbeMetadata.objects.update_or_create(
            interval=instance.sample, defaults=quantities
        )[0]
        metadata.probe_type.set(probe_types)

    def _create_igsn_identifier(self, instance, row):
        """Attach this row's IGSN reference to the interval as a SampleIdentifier.

        ``-``, blank and whitespace-only cells mean no identifier was given
        (FS-009 US-5) — every one of
        the 430 rows in the assessment team's own corpus that carries
        anything at all in this column carries the single value ``-``.
        Reads both column spellings the template has used, ``Ref_IGSN`` and
        the 2024-release ``igsn``, preferring the former when both are
        present.

        Looked up by (``value``, ``type``) rather than by the interval:
        ``_build_interval`` saves a new ``HeatFlowInterval`` on every call
        (docs/adr/0014-a-determination-without-an-identifier-is-its-row.md), so
        a re-imported row's interval is never the same row twice. An IGSN identifies one physical sample regardless of which
        interval currently represents it, so re-attaching the existing
        identifier to the row's current interval — rather than keying on
        the interval and creating a second row for the same value — is what
        makes a repeat import of an unchanged file a no-op instead of an
        integrity error against the identifier's own uniqueness constraint.

        That re-attachment is only ever right across runs. Within one file
        two intervals claiming the same IGSN is a contributor's mistake, and
        re-attaching would resolve it silently in favour of whichever row
        came last, leaving the earlier interval with no identifier and no
        indication that anything was dropped. ``_igsn_claims`` records what
        each value claimed during this run, so the second row is refused
        with an error naming the value instead.

        Runs the framework's own ``full_clean()`` before saving, so its
        format validation and normalisation apply, and reports a bad value
        as a row error the same way any other invalid cell in this resource
        does — by raising ``ValueError`` — rather than letting the
        framework's ``ValidationError`` escape unhandled.
        """
        interval = instance.sample
        if interval is None or not interval.pk:
            return

        value = None
        for column in ("Ref_IGSN", "igsn"):
            raw = row.get(column)
            if not is_blank_cell(raw):
                value = str(raw).strip()
                break
        if value is None:
            return

        claimed_by = self._igsn_claims.get(value)
        if claimed_by is not None and claimed_by != interval.pk:
            raise ValueError(
                _(
                    "Ref_IGSN: '%(value)s' is already used by another interval in"
                    " this file. An IGSN names one physical sample, so two"
                    " intervals cannot share one."
                )
                % {"value": value}
            )

        from fairdm.core.sample.models import SampleIdentifier
        from fairdm.core.vocabularies import IGSN

        try:
            identifier = SampleIdentifier.objects.get(type_id=IGSN, value=value)
            identifier.related = interval
        except SampleIdentifier.DoesNotExist:
            identifier = SampleIdentifier(related=interval, type_id=IGSN, value=value)

        try:
            identifier.full_clean()
        except ValidationError as exc:
            raise ValueError(
                _("Ref_IGSN: %(err)s") % {"err": "; ".join(exc.messages)}
            ) from exc
        identifier.save()
        self._igsn_claims[value] = interval.pk

    def _resolve_parent_by_location(self, row: dict):
        """Look up the parent ParentHeatFlow via HeatFlowSite location when ID_parent is absent."""
        lat = str(row.get("lat_NS") or "").strip()
        lon = str(row.get("long_EW") or "").strip()
        if not lat or not lon:
            return None
        try:
            point = HeatFlowSite.point_at(lat, lon)
        except ValueError:
            return None
        site = HeatFlowSite.objects.filter(location__equals=point).first()
        if site is None:
            return None
        return ParentHeatFlow.objects.filter(sample=site).first()

    def _child_natural_key(self, row: dict) -> str | None:
        """Return a stable natural key for no-ID child rows (no synthetic prefix).

        Keyed on site location, publication reference and this row's
        position in the file — not on ``q_top``/``q_bottom`` (see
        docs/adr/0014-a-determination-without-an-identifier-is-its-row.md):
        those are exactly the values a corrected depth interval
        changes, so keying on them turned a correction into a second
        determination. Position holds steady across a repeat import of
        the same rows in the same order, which is what "the same
        spreadsheet with one value changed" means in practice, and it
        still separates two genuinely distinct determinations at one
        site: each occupies its own row and so its own position.
        """
        lat = str(row.get("lat_NS") or "").strip()
        lon = str(row.get("long_EW") or "").strip()
        if not lat or not lon:
            return None
        pub_ref = str(row.get("publication_reference") or "").strip().lower()
        return f"{lat}:{lon}:{pub_ref}:{self._current_row_number}"

    # ------------------------------------------------------------------
    # Meta
    # ------------------------------------------------------------------

    class Meta:
        model = HeatFlow
        import_id_fields = ("ghfdb_id",)
        use_transactions = True
        clean_model_instances = True
        fields = (
            "ghfdb_id",
            "qc",
            "qc_uncertainty",
            "parent",
            "relevant_child",
            "c_comment",
            "expedition",
            "surface_temperature",
            "q_date",
            "lat_ns",
            "long_ew",
            "corr_hp_flag",
            "total_depth_md",
            "total_depth_tvd",
            "q_method",
            "q_top",
            "q_bottom",
            "probe_penetration",
            "probe_length",
            "probe_tilt",
            "probe_type",
            "publication_reference",
            "data_reference",
            "corr_is_flag",
            "corr_t_flag",
            "corr_s_flag",
            "corr_e_flag",
            "corr_topo_flag",
            "corr_pal_flag",
            "corr_sur_flag",
            "corr_conv_flag",
            "corr_hr_flag",
            "geo_lithology",
            "geo_stratigraphy",
            "t_grad_mean",
            "t_grad_uncertainty",
            "t_grad_mean_cor",
            "t_grad_uncertainty_cor",
            "t_method_top",
            "t_method_bottom",
            "t_shutin_top",
            "t_shutin_bottom",
            "t_corr_top",
            "t_corr_bottom",
            "t_number",
            "t_top_mean",
            "t_top_uncertainty",
            "t_bot_mean",
            "t_bot_uncertainty",
            "tc_mean",
            "tc_uncertainty",
            "tc_source",
            "tc_location",
            "tc_method",
            "tc_saturation",
            "tc_pT_conditions",
            "tc_pT_function",
            "tc_number",
            "tc_strategy",
            "igsn",
            "ref_igsn",
        )
