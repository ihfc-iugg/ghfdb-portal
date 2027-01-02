"""GHFDB parent-level import resource (HeatFlowSite + ParentHeatFlow).

Implements GHFDBParentImportResource which reads the GHFDB XLSX spreadsheet
and creates/updates parent-level records:
  - HeatFlowSite (name, location from lat_NS / long_EW, elevation, environment, etc.)
  - ParentHeatFlow (value, uncertainty, comment, corr_HP_flag)

Upsert key: ParentHeatFlow.ghfdb_id <- spreadsheet column ID_parent
For rows without ID_parent, upsert key is the HeatFlowSite location (lat_NS / long_EW).

References:
    - Fuchs et al. (2021). A new database structure for the IHFC Global Heat
      Flow Database. Earth System Science Data.
    - Fuchs et al. (2023). The Global Heat Flow Database: Update 2023.
"""

from typing import cast

from heat_flow.models import HeatFlowSite, ParentHeatFlow
from import_export import fields, widgets
from import_export.resources import ModelResource

from .validation import ExcludeFieldsSetAfterValidation
from .widgets import ParentWidget, QuantityWidget, YesNoWidget


class GHFDBParentImportResource(ExcludeFieldsSetAfterValidation, ModelResource):
    """Import resource for GHFDB parent-level data.

    Parses the parent-level columns of the GHFDB spreadsheet (those in
    PARENT_COLUMNS, plus the four geography columns Country, Region,
    Continent and Domain) and upserts
    ``ParentHeatFlow`` + ``HeatFlowSite`` records keyed on ``ID_parent``.
    For rows without an explicit ``ID_parent``, the upsert key is the site
    location (``lat_NS`` / ``long_EW``); ``ParentHeatFlow.ghfdb_id`` is left
    empty for such template rows so that synthetic keys never appear in the
    confirm-page diff view.
    """

    # Fields with direct model attribute mappings (field key == PARENT_COLUMNS entry)
    ID_parent = fields.Field(
        attribute="ghfdb_id", column_name="ID_parent", widget=widgets.IntegerWidget()
    )
    q = fields.Field(
        attribute="value",
        column_name="q",
        widget=QuantityWidget("mW/m^2"),
    )
    q_uncertainty = fields.Field(
        attribute="uncertainty",
        column_name="q_uncertainty",
        widget=QuantityWidget("mW/m^2"),
    )
    p_comment = fields.Field(
        attribute="comment",
        column_name="p_comment",
        default="",
    )
    corr_HP_flag = fields.Field(
        attribute="corr_HP_flag",
        column_name="corr_HP_flag",
        widget=YesNoWidget(),
        default="",
    )

    # Pass-through fields (no attribute) — values extracted from row by ParentWidget in
    # before_save_instance(); declared here so all PARENT_COLUMNS appear in resource.fields.
    name = fields.Field(column_name="name")
    lat_NS = fields.Field(column_name="lat_NS")
    long_EW = fields.Field(column_name="long_EW")
    elevation = fields.Field(column_name="elevation")
    environment = fields.Field(column_name="environment")
    total_depth_MD = fields.Field(column_name="total_depth_MD")
    total_depth_TVD = fields.Field(column_name="total_depth_TVD")
    explo_method = fields.Field(column_name="explo_method")
    explo_purpose = fields.Field(column_name="explo_purpose")
    Country = fields.Field(column_name="Country")
    Region = fields.Field(column_name="Region")
    Continent = fields.Field(column_name="Continent")
    Domain = fields.Field(column_name="Domain")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._parent_widget = ParentWidget()
        self._fairdm_dataset = None
        self.repeated_rows: set[int] = set()
        self.current_row_number = None

    # ------------------------------------------------------------------
    # Hooks
    # ------------------------------------------------------------------

    def before_import(self, dataset, **kwargs):
        """Store the caller's named FairDM dataset and mark repeated sites.

        FS-009 US-1: the import refuses to guess a dataset. A caller passing an
        already-resolved ``Dataset`` instance as ``fairdm_dataset`` reaches a
        private dataset the same as a public one — there is no lookup here
        to narrow to the default manager in the first place.
        """
        fairdm_dataset = kwargs.get("fairdm_dataset")
        if fairdm_dataset is None:
            raise ValueError(
                "GHFDBParentImportResource.import_data() requires a "
                "fairdm_dataset — the import refuses to choose one (FS-009 US-1)."
            )
        self._fairdm_dataset = fairdm_dataset

        # Inject ID_parent column when the upload template omits it entirely.
        # _check_import_id_fields() runs after before_import(), so adding the column
        # here ensures header validation passes.
        if "ID_parent" not in (dataset.headers or []):
            dataset.append_col(["" for _ in range(len(dataset))], header="ID_parent")

        # Import only the first row of each effective parent key. The other
        # rows stay in the dataset, so the library numbers every row as the
        # file does and a fault is reported against the row it is in; they are
        # passed over in skip_row(). For rows without ID_parent, a
        # (lat_NS, long_EW) tuple is the key.
        seen: set = set()
        self.repeated_rows = set()
        for number, row in enumerate(dataset.dict, start=1):
            id_parent = str(row.get("ID_parent") or "").strip()
            if id_parent:
                key: object = id_parent
            else:
                lat = str(row.get("lat_NS") or "").strip()
                lon = str(row.get("long_EW") or "").strip()
                key = (lat, lon)
            if key in seen:
                self.repeated_rows.add(number)
                continue
            seen.add(key)

    def before_import_row(self, row, **kwargs):
        """Record this row's position in the file, for skip_row()."""
        self.current_row_number = kwargs.get("row_number")

    def skip_row(self, instance, original, row, import_validation_errors=None):
        """Pass over a row whose site an earlier row of the file already carries."""
        return self.current_row_number in self.repeated_rows

    def get_or_init_instance(self, instance_loader, row):
        """Return (instance, is_create) using location-based lookup for no-ID rows."""
        id_parent = str(row.get("ID_parent") or "").strip()
        if id_parent:
            return super().get_or_init_instance(instance_loader, row)

        # For rows without ID_parent: look up via HeatFlowSite location.
        lat = str(row.get("lat_NS") or "").strip()
        lon = str(row.get("long_EW") or "").strip()
        if lat and lon:
            try:
                site = HeatFlowSite.objects.filter(
                    location__equals=HeatFlowSite.point_at(lat, lon)
                ).first()
                if site is not None:
                    parent_hf = ParentHeatFlow.objects.filter(sample=site).first()
                    if parent_hf is not None:
                        return parent_hf, False
            except ValueError:
                pass
        return self.init_instance(row), True

    def before_save_instance(self, instance, row, **kwargs):
        """Save the HeatFlowSite and link it to the ParentHeatFlow."""
        if not instance.dataset_id:
            instance.dataset = self._fairdm_dataset

        id_parent = row.get("ID_parent") or ""
        site = self._get_or_create_site(id_parent, row)
        instance.sample = site

        # name is a required field; fall back to the resolved site's name
        # when the row carries no identifier of its own (#206).
        instance.name = str(id_parent).strip() or site.name

    def after_save_instance(self, instance, row, **kwargs):
        """Apply M2M relations (explo_purpose) to the site."""
        if instance.sample_id:
            self._parent_widget.set_m2m_relations(instance.sample)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _get_or_create_site(self, id_parent: str, row: dict) -> HeatFlowSite:
        """Return the HeatFlowSite for this parent row, creating it if needed.

        Coordinates identify the site (FS-009 US-4): the row's location is
        looked up first, whether or not the row carries an ``ID_parent``.
        ``ID_parent`` is consulted only when the coordinates do not already
        resolve to an existing site, so the two lookups cannot disagree and
        a row cannot create a second site at an occupied coordinate pair.
        """
        new_site = self._parent_widget.clean(row.get("name"), row=row)

        existing_by_location = None
        if new_site is not None and new_site.location is not None:
            existing_by_location = HeatFlowSite.objects.filter(
                location__equals=new_site.location
            ).first()

        if existing_by_location is not None:
            site = existing_by_location
            # Record the identifier on a site that has none, so a later row
            # with that identifier and no coordinates resolves here instead
            # of creating a duplicate; never overwrite one already set (#206).
            if id_parent and not site.local_id:
                site.local_id = id_parent
        elif id_parent:
            # Use Sample.local_id (inherited) to upsert the site when the row's
            # coordinates did not resolve one and ID_parent is present.
            try:
                site = HeatFlowSite.objects.get(local_id=id_parent)
            except HeatFlowSite.DoesNotExist:
                site = new_site or HeatFlowSite()
                site.local_id = id_parent
        else:
            site = new_site or HeatFlowSite()

        if new_site is not None:
            for field_name in [
                "name",
                "environment",
                "explo_method",
                "elevation",
                "length",
                "vertical_depth",
                "country",
                "region",
                "continent",
                "domain",
            ]:
                setattr(site, field_name, getattr(new_site, field_name))

            if new_site.location is not None:
                site.location = new_site.location

        if not site.dataset_id:
            site.dataset = self._fairdm_dataset

        site.save()
        return cast(HeatFlowSite, site)

    # ------------------------------------------------------------------
    # Meta
    # ------------------------------------------------------------------

    class Meta:
        model = ParentHeatFlow
        import_id_fields = ("ID_parent",)
        use_transactions = True
        clean_model_instances = True
        fields = (
            "ID_parent",
            "q",
            "q_uncertainty",
            "name",
            "lat_NS",
            "long_EW",
            "elevation",
            "environment",
            "p_comment",
            "corr_HP_flag",
            "total_depth_MD",
            "total_depth_TVD",
            "explo_method",
            "explo_purpose",
            "Country",
            "Region",
            "Continent",
            "Domain",
        )
