"""GHFDB proxy queryset and manager.

Provides ``GHFDBChildQuerySet`` with two key methods:

* ``as_ghfdb_flat()`` — annotates all 40 scalar columns (via
  ``select_related`` and ``F()`` expressions, plus two constant-``Value()``
  columns nothing resolves and a correlated subquery reading ``Ref_IGSN``
  through the interval's sample identifier relationship), plus 9
  correction-flag subqueries; ≤2 DB queries, constant regardless of row
  count.

* ``for_export()`` — calls ``as_ghfdb_flat()`` and chains
  ``prefetch_related()`` for all 16 M2M paths; 18 DB queries, constant
  (measured: 1 main query, 16 prefetch queries, 1 content-type lookup).

References:
    - Fuchs et al. (2021). A new database structure for the IHFC Global Heat
      Flow Database. Earth System Science Data.
    - Fuchs et al. (2023). The Global Heat Flow Database: Update 2023.
"""

from typing import Any, cast

from django.db.models import (
    Case,
    CharField,
    Count,
    DecimalField,
    F,
    FloatField,
    Func,
    OuterRef,
    Q,
    Subquery,
    Value,
    When,
)
from django.db.models.functions import Cast, Coalesce
from polymorphic.managers import PolymorphicManager, PolymorphicQuerySet


def published_coordinate(function: str, location: str) -> Cast:
    """Read one coordinate of a site's point as the GHFDB publishes it.

    The database function (``ST_Y`` for ``lat_NS``, ``ST_X`` for
    ``long_EW``) reads the coordinate, and the cast keeps it to five
    decimal places, the precision and the ``Decimal`` type the published
    columns have always carried.

    Args:
        function: ``"ST_Y"`` for the latitude or ``"ST_X"`` for the longitude.
        location: The lookup path to the site's ``location`` point.

    Returns:
        An expression giving the coordinate as a five-decimal ``Decimal``.
    """
    return Cast(
        Func(F(location), function=function, output_field=FloatField()),
        DecimalField(max_digits=8, decimal_places=5),
    )


def published_concept(path: str) -> Func:
    """Read a concept-valued column of a site as the GHFDB publishes it.

    A concept field stores the concept's address, and the published column is the
    last part of that address, the concept's identifier.

    Args:
        path: The lookup path to the site's concept field.

    Returns:
        An expression giving the concept's identifier, or null when none is set.
    """
    return Func(
        F(path),
        Value("/"),
        Value(-1),
        function="split_part",
        output_field=CharField(),
    )


def _correction_subqueries() -> dict[str, Subquery]:
    """Return 9 correlated Subquery annotations, one per correction type.

    Each subquery selects ``HeatFlowCorrection.status`` for the given
    ``correction_type``, keyed as ``corr_{type}_flag``, with an empty status written
    as the published ``-``.  A child with no row for the type gets no value.  Because
    ``unique_together = [("heat_flow", "correction_type")]`` holds,
    each subquery is satisfied by an index-only scan.
    """
    from heat_flow.models import HeatFlowCorrection

    annotations: dict[str, Subquery] = {}
    correction_model = cast(Any, HeatFlowCorrection)
    for choice_value, _label in correction_model.CorrectionTypeChoices.choices:
        col_name = f"corr_{choice_value}_flag"
        annotations[col_name] = Subquery(
            correction_model.objects.filter(
                heat_flow=OuterRef("pk"),
                correction_type=choice_value,
            )
            .annotate(
                flag=Case(
                    When(status="", then=Value("-")),
                    default=F("status"),
                    output_field=CharField(),
                )
            )
            .values("flag")[:1],
            output_field=CharField(),
        )
    return annotations


def _ref_igsn_annotation() -> Coalesce:
    """Return the correlated subquery for the published ``Ref_IGSN`` column.

    ``HeatFlow.sample_id`` already is the interval's ``Sample`` primary
    key — multi-table inheritance shares it with the concrete
    ``HeatFlowInterval`` row — so this correlates directly against
    ``SampleIdentifier.related_id`` without walking the
    ``heatflowinterval`` accessor. One subquery evaluated by the database
    as part of the single query, the same way the correction-flag
    subqueries above are, not a further query per row.
    """
    from fairdm.core.sample.models import SampleIdentifier
    from fairdm.core.vocabularies import IGSN

    return Coalesce(
        Subquery(
            SampleIdentifier.objects.filter(
                related_id=OuterRef("sample_id"), type_id=IGSN
            ).values("value")[:1],
            output_field=CharField(),
        ),
        Value(""),
        output_field=CharField(),
    )


class GHFDBChildQuerySet(PolymorphicQuerySet):
    """QuerySet for the ``GHFDBChild`` proxy model with flat-row annotation helpers."""

    def as_ghfdb_flat(self) -> "GHFDBChildQuerySet":
        """Annotate the queryset with every scalar GHFDB column.

        Executes ≤2 DB queries total (main query + optional content-type
        lookup), regardless of the number of rows returned.

        Scalar columns are sourced via ``select_related`` traversal and
        ``F()`` expressions; correction flags via correlated subqueries.

        ``HeatFlow.sample`` (FK on ``Measurement``) points to the
        ``Sample`` polymorphic root, NOT directly to ``HeatFlowInterval``.
        To reach ``HeatFlowInterval``-specific fields (depth columns,
        probe metadata) the MTI child accessor ``heatflowinterval`` must be
        used in the lookup path, e.g.::

            F("sample__heatflowinterval__top")

        Similarly, to reach the ``HeatFlowSite`` the path continues through
        the ``HeatFlowInterval.site`` FK::

            F("sample__heatflowinterval__site__elevation")
        """
        qs = self.select_related(
            "sample",
            "sample__heatflowinterval",
            "sample__heatflowinterval__site",
            "sample__heatflowinterval__probe_metadata",
            "parent",
            "thermal_gradient",
            "thermal_conductivity",
        )

        scalar_annotations = {
            # Child-level identifiers / values
            "ID_parent": F("parent__ghfdb_id"),
            "qc": F("value"),
            "qc_uncertainty": F("uncertainty"),
            "relevant_child": F("is_relevant"),
            "q_date": F("date_acquired"),
            "quality_child": F("quality"),
            # The submission template renamed this field to
            # ``surface_temperature``; the published column keeps the
            # released name ``water_temperature``.
            "water_temperature": F("surface_temperature"),
            # Site-level scalars (from HeatFlowSite via interval → site).
            # 'name' conflicts with a Measurement base-class field, hence
            # the 'site_name' annotation key.
            "site_name": F("sample__heatflowinterval__site__name"),
            "lat_NS": published_coordinate(
                "ST_Y", "sample__heatflowinterval__site__location"
            ),
            "long_EW": published_coordinate(
                "ST_X", "sample__heatflowinterval__site__location"
            ),
            "elevation": F("sample__heatflowinterval__site__elevation"),
            "environment": published_concept(
                "sample__heatflowinterval__site__environment"
            ),
            "explo_method": published_concept(
                "sample__heatflowinterval__site__explo_method"
            ),
            "site_country": F("sample__heatflowinterval__site__country"),
            "site_region": F("sample__heatflowinterval__site__region"),
            "site_continent": F("sample__heatflowinterval__site__continent"),
            "site_domain": F("sample__heatflowinterval__site__domain"),
            "total_depth_MD": F("sample__heatflowinterval__site__length"),
            "total_depth_TVD": F("sample__heatflowinterval__site__vertical_depth"),
            # Parent heat flow scalars
            "q": F("parent__value"),
            "q_uncertainty": F("parent__uncertainty"),
            "corr_HP_flag": F("parent__corr_HP_flag"),
            "p_comment": F("parent__comment"),
            "quality_parent": F("parent__quality"),
            # Depth interval scalars (via HeatFlowInterval MTI accessor)
            "q_top": F("sample__heatflowinterval__top"),
            "q_bottom": F("sample__heatflowinterval__bottom"),
            # Thermal gradient scalars (GHFDB column names)
            "T_grad_mean": F("thermal_gradient__value"),
            "T_grad_uncertainty": F("thermal_gradient__uncertainty"),
            "T_grad_mean_cor": F("thermal_gradient__corrected_value"),
            "T_grad_uncertainty_cor": F("thermal_gradient__corrected_uncertainty"),
            "T_shutin_top": F("thermal_gradient__shutin_top"),
            "T_shutin_bottom": F("thermal_gradient__shutin_bottom"),
            "T_number": F("thermal_gradient__number"),
            # Thermal conductivity scalars
            "tc_mean": F("thermal_conductivity__value"),
            "tc_uncertainty": F("thermal_conductivity__uncertainty"),
            "tc_number": F("thermal_conductivity__number"),
            # Probe metadata scalars (via HeatFlowInterval MTI accessor)
            "probe_penetration": F(
                "sample__heatflowinterval__probe_metadata__penetration"
            ),
            "probe_length": F("sample__heatflowinterval__probe_metadata__length"),
            "probe_tilt": F("sample__heatflowinterval__probe_metadata__tilt"),
            # Ref_IGSN resolves through the interval's sample identifier
            # relationship: empty when the interval carries no IGSN.
            "Ref_IGSN": _ref_igsn_annotation(),
            # Columns nothing resolves: HeatFlow has no reference
            # relationship at all. Explicitly empty rather than a
            # defensive getattr, so a reader cannot mistake a guard for a
            # working accessor.
            "publication_reference": Value("", output_field=CharField()),
            "data_reference": Value("", output_field=CharField()),
        }

        qs = qs.annotate(**scalar_annotations)
        qs = qs.annotate(**_correction_subqueries())
        return cast("GHFDBChildQuerySet", qs)

    def for_export(self) -> "GHFDBChildQuerySet":
        """Return a queryset ready for XLSX export.

        Flat scalar annotations plus all 16 M2M relations pre-fetched.
        Executes 18 DB queries total (1 main + 16 prefetch-related queries,
        one per M2M relation, plus 1 content-type lookup), all constant
        regardless of row count.
        """
        qs = self.as_ghfdb_flat().prefetch_related(
            "method",
            "sample__heatflowinterval__site__explo_purpose",
            "thermal_gradient__method_top",
            "thermal_gradient__method_bottom",
            "thermal_gradient__correction_top",
            "thermal_gradient__correction_bottom",
            "thermal_conductivity__source",
            "thermal_conductivity__conductivity_location",
            "thermal_conductivity__method",
            "thermal_conductivity__saturation",
            "thermal_conductivity__pT_conditions",
            "thermal_conductivity__pT_function",
            "thermal_conductivity__strategy",
            "sample__heatflowinterval__probe_metadata__probe_type",
            "sample__heatflowinterval__lithology",
            "sample__heatflowinterval__stratigraphy",
            "sample__heatflowinterval__age",
        )
        return cast("GHFDBChildQuerySet", qs)


class GHFDBChildManager(PolymorphicManager):
    """Custom manager for the ``GHFDBChild`` proxy model.

    Default queryset is scoped to records where ``ghfdb_id`` is set — i.e.
    only published GHFDB entries are visible.
    """

    def get_queryset(self) -> GHFDBChildQuerySet:
        """Scope the default queryset to published GHFDB entries."""
        # cast: PolymorphicQuerySet is untyped, so .filter() erases to Any.
        return cast(
            GHFDBChildQuerySet,
            GHFDBChildQuerySet(self.model, using=self._db).filter(
                ghfdb_id__isnull=False
            ),
        )

    def as_ghfdb_flat(self) -> GHFDBChildQuerySet:
        """Delegate to ``GHFDBChildQuerySet.as_ghfdb_flat()``."""
        return self.get_queryset().as_ghfdb_flat()

    def for_export(self) -> GHFDBChildQuerySet:
        """Delegate to ``GHFDBChildQuerySet.for_export()``."""
        return self.get_queryset().for_export()


class GHFDBParentQuerySet(PolymorphicQuerySet):
    """QuerySet for the GHFDBParent proxy model with parent-level annotation helpers.

    References:
        - Fuchs et al. (2021). A new database structure for the IHFC Global Heat
          Flow Database. Earth System Science Data.
        - Fuchs et al. (2023). The Global Heat Flow Database: Update 2023.
    """

    def with_child_counts(self) -> "GHFDBParentQuerySet":
        """Annotate each parent record with child counts.

        Adds:
        - ``total_children`` — count of all linked ``HeatFlow`` children.
        - ``relevant_children`` — count of children where ``is_relevant=True``.

        Executes in a constant 1 DB query regardless of row count.
        """
        return cast(
            "GHFDBParentQuerySet",
            self.annotate(
                total_children=Count("children"),
                relevant_children=Count(
                    "children", filter=Q(children__is_relevant=True)
                ),
            ),
        )

    def with_visible_child_counts(self, user) -> "GHFDBParentQuerySet":
        """Annotate each parent with the children *user* may open.

        Adds ``total_children`` and ``relevant_children`` as
        ``with_child_counts()`` does, but over the children FairDM's
        ``visible_to`` lets *user* see, so a row never counts a child its window
        would not name. The visible children are one subquery, not a join per
        row.

        Args:
            user: The visitor, signed in or anonymous.

        Returns:
            The queryset with both counts annotated.
        """
        from heat_flow.models import HeatFlow

        visible = Q(
            children__in=HeatFlow.objects.visible_to(user).values("pk"),
        )
        return cast(
            "GHFDBParentQuerySet",
            self.annotate(
                total_children=Count("children", filter=visible),
                relevant_children=Count(
                    "children", filter=visible & Q(children__is_relevant=True)
                ),
            ),
        )

    def with_children(self) -> "GHFDBParentQuerySet":
        """Prefetch linked child records and the site's exploration purposes.

        Exploration purpose is the one many-valued published parent column,
        excluded from ``as_ghfdb_flat()``'s annotations for the reason
        recorded there.

        After calling this, accessing ``parent.children.all()`` and
        ``parent.sample.heatflowsite.explo_purpose.all()`` will not fire
        additional queries. A fixed cost that does not grow with row count:
        measured at 7 queries for one site, through the polymorphic
        inheritance chain the second prefetch walks.
        """
        return cast(
            "GHFDBParentQuerySet",
            self.prefetch_related(
                "children",
                # The one many-valued published parent column. It cannot be
                # annotated: F() across a many-to-many joins the through table
                # and returns one row per site-and-purpose pair.
                "sample__heatflowsite__explo_purpose",
            ),
        )

    def as_ghfdb_flat(self) -> "GHFDBParentQuerySet":
        """Annotate parent queryset with all scalar PARENT_COLUMNS fields.

        Annotation keys use canonical PARENT_COLUMNS names (e.g. ``'q'``,
        ``'lat_NS'``, ``'total_depth_MD'``).  The M2M field
        ``explo_purpose`` is excluded; callers must prefetch it separately.

        Executes ≤2 DB queries (main + optional content-type lookup),
        constant regardless of row count.
        """
        qs = self.select_related(
            "sample",
            "sample__heatflowsite",
        )
        scalar_annotations = {
            "ID_parent": F("ghfdb_id"),
            "q": F("value"),
            "q_uncertainty": F("uncertainty"),
            "p_comment": F("comment"),
            # corr_HP_flag is a direct model field on HeatFlowParent;
            # accessible as obj.corr_HP_flag without annotation.
            # 'name' conflicts with a Measurement base-class field, hence
            # the 'site_name' annotation key.
            "site_name": F("sample__name"),
            "lat_NS": published_coordinate("ST_Y", "sample__location"),
            "long_EW": published_coordinate("ST_X", "sample__location"),
            "elevation": F("sample__heatflowsite__elevation"),
            "environment": published_concept("sample__heatflowsite__environment"),
            "explo_method": published_concept("sample__heatflowsite__explo_method"),
            "total_depth_MD": F("sample__heatflowsite__length"),
            "total_depth_TVD": F("sample__heatflowsite__vertical_depth"),
            "quality_parent": F("quality"),
        }
        return cast("GHFDBParentQuerySet", qs.annotate(**scalar_annotations))


class GHFDBParentManager(PolymorphicManager):
    """Custom manager for the ``GHFDBParent`` proxy model.

    Default queryset is scoped to records where ``ghfdb_id`` is set — i.e.
    only published GHFDB parent entries are visible.
    """

    def get_queryset(self) -> GHFDBParentQuerySet:
        """Scope the default queryset to published GHFDB parent entries."""
        # cast: PolymorphicQuerySet is untyped, so .filter() erases to Any.
        return cast(
            GHFDBParentQuerySet,
            GHFDBParentQuerySet(self.model, using=self._db).filter(
                ghfdb_id__isnull=False
            ),
        )

    def with_child_counts(self) -> GHFDBParentQuerySet:
        """Delegate to ``GHFDBParentQuerySet.with_child_counts()``."""
        return self.get_queryset().with_child_counts()

    def with_visible_child_counts(self, user) -> GHFDBParentQuerySet:
        """Delegate to ``GHFDBParentQuerySet.with_visible_child_counts()``."""
        return self.get_queryset().with_visible_child_counts(user)

    def with_children(self) -> GHFDBParentQuerySet:
        """Delegate to ``GHFDBParentQuerySet.with_children()``."""
        return self.get_queryset().with_children()

    def as_ghfdb_flat(self) -> GHFDBParentQuerySet:
        """Delegate to ``GHFDBParentQuerySet.as_ghfdb_flat()``."""
        return self.get_queryset().as_ghfdb_flat()
