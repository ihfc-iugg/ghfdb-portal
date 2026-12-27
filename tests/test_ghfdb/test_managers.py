# Tests for the two proxy querysets and their managers.

import pathlib

import pytest
from fairdm.core.vocabularies import IGSN
from heat_flow.vocabularies import GEOGRAPHIC_ENVIRONMENT, identifier, term

from project.ghfdb.columns import PublishedColumns
from project.ghfdb.constants import CHILD_COLUMNS, CORRECTION_COL_MAP
from tests.factories import (
    HeatFlowFactory,
    HeatFlowSiteFactory,
    ParentHeatFlowFactory,
)

pytestmark = pytest.mark.ghfdb


def many_valued_reader(accessor):
    """Return a callable reading the related queryset at the dot-separated
    *accessor* off a row — the same path ``ColumnDisplay.many_valued``
    walks, stopped one step short of joining the labels, so a test can
    evaluate the queryset itself to prove no further query is issued.
    """
    segments = accessor.split(".")

    def read(row):
        target = row
        for segment in segments:
            target = getattr(target, segment)
        return target.all()

    return read


class TestGHFDBChildQuerySet:
    @pytest.mark.django_db
    def test_as_ghfdb_flat_queryset_operations(self, heat_flow_chain):
        from project.ghfdb.models import GHFDBChild

        qs = GHFDBChild.objects.as_ghfdb_flat()

        count = qs.count()
        assert count >= 1

        filtered = qs.filter(pk=heat_flow_chain.pk)
        assert filtered.count() == 1

        ordered = list(qs.order_by("pk"))
        assert len(ordered) >= 1

    @pytest.mark.django_db
    def test_as_ghfdb_flat_annotation_keys_match_ghfdb_columns(self):
        from project.ghfdb.models import GHFDBChild

        qs = GHFDBChild.objects.none().as_ghfdb_flat()
        annotations = qs.query.annotations

        present = (
            "q",
            "q_uncertainty",
            "site_name",
            "elevation",
            "corr_HP_flag",
            "total_depth_MD",
            "total_depth_TVD",
            "ID_parent",
            "explo_method",
            "lat_NS",
            "long_EW",
        )
        for key in present:
            assert key in annotations, key

        absent = (
            "p_q",
            "p_q_uncertainty",
            "site_elevation",
            "p_corr_hp_flag",
            "total_depth_md",
            "total_depth_tvd",
            "id_parent",
            "site_explo_method",
        )
        for key in absent:
            assert key not in annotations, key


class TestChildExportQuerySet:
    # ``for_export()``'s complete row. FS-006 research.md, 002's R3: fifteen published
    # child columns are many-valued and cannot be annotated, so the complete row is read
    # after ``for_export()`` rather than after ``as_ghfdb_flat()`` alone.

    # Read from the published-column mapping rather than restated here — that
    # mapping is the one place a published column's accessor is decided.
    MANY_VALUED_CHILD_ACCESSORS = {
        name: many_valued_reader(entry.accessor)
        for name, entry in PublishedColumns.ENTRIES.items()
        if entry.group == PublishedColumns.MANY_VALUED and name in CHILD_COLUMNS
    }

    NOTHING_RESOLVES_CHILD_COLUMNS = frozenset(
        {"publication_reference", "data_reference"}
    )

    @pytest.mark.django_db
    def test_every_published_child_column_resolves_on_the_complete_row(
        self, published_chain
    ):
        # FS-006 US-1 scenario 1: every CHILD_COLUMNS entry — scalar, many-valued and
        # the two that resolve to nothing — is readable on the row after
        # ``for_export()``.
        from project.ghfdb.constants import CHILD_COLUMNS
        from project.ghfdb.models import GHFDBChild

        record = GHFDBChild.objects.for_export().get(pk=published_chain.pk)

        for column in CHILD_COLUMNS:
            accessor = self.MANY_VALUED_CHILD_ACCESSORS.get(column)
            if accessor is not None:
                accessor(record)
            else:
                getattr(record, column)

    @pytest.mark.django_db
    def test_query_count_is_equal_at_two_row_counts(
        self, constant_query_count, published_chains
    ):
        from project.ghfdb.models import GHFDBChild

        def call():
            list(GHFDBChild.objects.for_export())

        constant_query_count(published_chains, call)

    @pytest.mark.django_db
    def test_many_valued_columns_read_without_further_queries(
        self, django_assert_num_queries, published_chains
    ):
        # FS-006 US-1 scenario 2: after the queryset is evaluated, reading every
        # many-valued column on every row costs nothing further.
        from project.ghfdb.models import GHFDBChild

        published_chains(2)
        rows = list(GHFDBChild.objects.for_export())
        assert len(rows) == 2

        with django_assert_num_queries(0):
            for row in rows:
                for accessor in self.MANY_VALUED_CHILD_ACCESSORS.values():
                    list(accessor(row))

    @pytest.mark.django_db
    def test_columns_nothing_resolves_are_present_and_empty(self, published_chain):
        # FS-006 US-1 scenario 1: publication_reference and data_reference are on the
        # row and empty. ``Ref_IGSN`` moved out of this group under FS-009 — see
        # ``TestRefIgsnAnnotation``.
        from project.ghfdb.models import GHFDBChild

        record = GHFDBChild.objects.for_export().get(pk=published_chain.pk)

        for column in self.NOTHING_RESOLVES_CHILD_COLUMNS:
            assert getattr(record, column) == ""


class TestRefIgsnAnnotation:
    # ``Ref_IGSN`` resolves through the interval's sample identifier relationship
    # (FS-009) rather than the constant empty string it used to be.

    @pytest.mark.django_db
    def test_empty_when_the_interval_carries_no_identifier(self, published_chain):
        from project.ghfdb.models import GHFDBChild

        record = GHFDBChild.objects.as_ghfdb_flat().get(pk=published_chain.pk)
        assert record.Ref_IGSN == ""

    @pytest.mark.django_db
    def test_reads_the_intervals_igsn_identifier(self, published_chain):
        from fairdm.core.sample.models import SampleIdentifier

        from project.ghfdb.models import GHFDBChild

        SampleIdentifier.objects.create(
            related=published_chain.sample, type_id=IGSN, value="10.60516/AU1101"
        )

        record = GHFDBChild.objects.as_ghfdb_flat().get(pk=published_chain.pk)
        assert record.Ref_IGSN == "10.60516/AU1101"

    @pytest.mark.django_db
    def test_reading_it_on_every_row_costs_no_further_query(
        self, django_assert_num_queries, published_chains
    ):
        # The annotation is a correlated subquery evaluated by the database as part of
        # the one query, not a further query per row.
        from project.ghfdb.models import GHFDBChild

        published_chains(2)
        rows = list(GHFDBChild.objects.as_ghfdb_flat())
        assert len(rows) == 2

        with django_assert_num_queries(0):
            for row in rows:
                assert row.Ref_IGSN == ""


class TestGHFDBChildManager:
    @pytest.mark.django_db
    def test_determination_without_a_published_identifier_is_absent(
        self, unpublished_chain
    ):
        # FS-006 US-1 scenario 6: the unpublished chain's determination is absent from
        # ``GHFDBChild.objects``, and present on ``HeatFlow.objects`` so the fixture is
        # proven to exist.
        from heat_flow.models import HeatFlow

        from project.ghfdb.models import GHFDBChild

        assert HeatFlow.objects.filter(pk=unpublished_chain.pk).exists()
        assert not GHFDBChild.objects.filter(pk=unpublished_chain.pk).exists()

    @pytest.mark.django_db
    def test_scope_survives_filtering_ordering_counting_slicing_and_chaining(
        self, published_chain, unpublished_chain
    ):
        # FS-006 US-1 scenarios 5 and 6: the published-only restriction holds after each
        # operation, and after two chained together. FS-006 research.md (002's R6)
        # records that the manager alone proves less than it appears to.
        from project.ghfdb.models import GHFDBChild

        unpublished_pk = unpublished_chain.pk

        assert unpublished_pk not in set(
            GHFDBChild.objects.filter(pk__gt=0).values_list("pk", flat=True)
        )
        assert unpublished_pk not in set(
            GHFDBChild.objects.order_by("pk").values_list("pk", flat=True)
        )
        assert GHFDBChild.objects.count() == 1
        assert unpublished_pk not in {
            record.pk for record in GHFDBChild.objects.all()[:10]
        }
        assert unpublished_pk not in set(
            GHFDBChild.objects.filter(pk__gt=0)
            .order_by("pk")
            .values_list("pk", flat=True)
        )

    @pytest.mark.django_db
    def test_ordinary_operations_match_the_model_it_stands_in_for(
        self, published_chain, unpublished_chain
    ):
        # FS-006 US-1 scenario 5: filtering, ordering, counting and slicing through the
        # proxy return what the same operations return on ``HeatFlow`` restricted to
        # published rows.
        from heat_flow.models import HeatFlow

        from project.ghfdb.models import GHFDBChild

        reference = HeatFlow.objects.filter(ghfdb_id__isnull=False)

        assert GHFDBChild.objects.count() == reference.count()
        assert set(GHFDBChild.objects.values_list("pk", flat=True)) == set(
            reference.values_list("pk", flat=True)
        )
        assert list(
            GHFDBChild.objects.order_by("pk").values_list("pk", flat=True)
        ) == list(reference.order_by("pk").values_list("pk", flat=True))
        assert list(
            GHFDBChild.objects.order_by("pk")[:1].values_list("pk", flat=True)
        ) == list(reference.order_by("pk")[:1].values_list("pk", flat=True))


class TestChildFlattening:
    # Published CHILD_COLUMNS reached only through a many-to-many relation
    # (verified against the model graph). Not read from constants.py: that
    # module holds the flat column list, not this classification of it.
    MANY_VALUED_CHILD_COLUMNS = frozenset(
        {
            "q_method",
            "probe_type",
            "geo_lithology",
            "geo_stratigraphy",
            "T_method_top",
            "T_method_bottom",
            "T_corr_top",
            "T_corr_bottom",
            "tc_source",
            "tc_location",
            "tc_method",
            "tc_saturation",
            "tc_pT_conditions",
            "tc_pT_function",
            "tc_strategy",
        }
    )

    # Published CHILD_COLUMNS with no data behind them at all (FS-006).
    # ``Ref_IGSN`` moved out of this group under FS-009.
    NOTHING_RESOLVES_CHILD_COLUMNS = frozenset(
        {"publication_reference", "data_reference"}
    )

    @pytest.mark.django_db
    def test_every_scalar_published_child_column_resolves_on_every_row(
        self, published_chains
    ):
        # FS-006 US-1 scenario 1: every CHILD_COLUMNS entry that is neither many-valued
        # nor one of the two that resolve to nothing is readable, without error, on
        # every row.
        from project.ghfdb.constants import CHILD_COLUMNS
        from project.ghfdb.models import GHFDBChild

        scalar_columns = [
            column
            for column in CHILD_COLUMNS
            if column not in self.MANY_VALUED_CHILD_COLUMNS
            and column not in self.NOTHING_RESOLVES_CHILD_COLUMNS
        ]
        published_chains(2)

        for record in GHFDBChild.objects.as_ghfdb_flat():
            for column in scalar_columns:
                getattr(record, column)

    @pytest.mark.django_db
    def test_the_sites_representative_value_is_restated_on_every_row(
        self, published_chain
    ):
        # FS-006 US-1 scenario 1: the parent/site block reaches the child row, because
        # the published file restates it per row.
        from project.ghfdb.models import GHFDBChild

        site = published_chain.sample.site
        parent = published_chain.parent
        record = GHFDBChild.objects.as_ghfdb_flat().get(pk=published_chain.pk)

        assert record.site_name == site.name
        assert record.site_country == site.country
        assert record.site_continent == site.continent
        # The annotation reads the concept's identifier; the descriptor on the model
        # instance resolves the stored address to its concept.
        assert record.environment == identifier(site.environment)
        assert record.ID_parent == parent.ghfdb_id
        # QuantityField wraps the annotated value in a Quantity; compare
        # magnitudes rather than the object forms.
        assert getattr(record.q, "magnitude", record.q) == parent.value

    @pytest.mark.django_db
    def test_quality_parent_reads_the_parents_own_quality(self, published_chain):
        # FS-007 US-3 scenario 3: the released row restates the parent's quality
        # alongside the child's own, the same way the rest of the parent block is
        # restated on every row.
        from project.ghfdb.models import GHFDBChild

        parent = published_chain.parent
        parent.quality = "A1"
        parent.save()

        record = GHFDBChild.objects.as_ghfdb_flat().get(pk=published_chain.pk)

        assert record.quality_parent == parent.quality

    @pytest.mark.django_db
    def test_query_count_is_equal_at_two_row_counts(
        self, constant_query_count, published_chains
    ):
        from project.ghfdb.models import GHFDBChild

        def call():
            list(GHFDBChild.objects.as_ghfdb_flat())

        constant_query_count(published_chains, call)

    @pytest.mark.django_db
    def test_a_row_without_a_gradient_is_returned_with_those_columns_empty(
        self, chain_without_gradient
    ):
        # FS-006 US-1 scenario 3: a missing gradient empties its own columns without
        # dropping the row or raising.
        from project.ghfdb.models import GHFDBChild

        record = GHFDBChild.objects.as_ghfdb_flat().get(pk=chain_without_gradient.pk)

        assert record.T_grad_mean is None
        assert record.T_grad_uncertainty is None
        assert record.T_grad_mean_cor is None
        assert record.T_grad_uncertainty_cor is None
        assert record.T_shutin_top is None
        assert record.T_shutin_bottom is None
        assert record.T_number is None

    @pytest.mark.django_db
    def test_a_row_without_a_conductivity_is_returned_with_those_columns_empty(
        self, chain_without_conductivity
    ):
        from project.ghfdb.models import GHFDBChild

        record = GHFDBChild.objects.as_ghfdb_flat().get(
            pk=chain_without_conductivity.pk
        )

        assert record.tc_mean is None
        assert record.tc_uncertainty is None
        assert record.tc_number is None

    @pytest.mark.django_db
    def test_a_row_without_probe_metadata_is_returned_with_those_columns_empty(
        self, chain_without_probe_metadata
    ):
        from project.ghfdb.models import GHFDBChild

        record = GHFDBChild.objects.as_ghfdb_flat().get(
            pk=chain_without_probe_metadata.pk
        )

        assert record.probe_penetration is None
        assert record.probe_length is None
        assert record.probe_tilt is None

    @pytest.mark.django_db
    @pytest.mark.parametrize("column_name", list(CORRECTION_COL_MAP))
    def test_a_missing_correction_leaves_only_its_own_column_empty(
        self, chain_missing_correction, column_name
    ):
        # FS-006 US-1 scenario 4, parametrised over the nine correction types: the
        # scenario requires each one proven independently.
        from project.ghfdb.models import GHFDBChild

        correction_type = CORRECTION_COL_MAP[column_name]
        child = chain_missing_correction(correction_type)
        record = GHFDBChild.objects.as_ghfdb_flat().get(pk=child.pk)

        assert getattr(record, column_name) is None
        for other_column, other_type in CORRECTION_COL_MAP.items():
            if other_type == correction_type:
                continue
            assert getattr(record, other_column) is not None

    @pytest.mark.django_db
    def test_annotations_carry_their_published_names(self):
        # FS-006 US-1 scenario 1: every annotation key equals its published column name,
        # except a declared collision list, and each name on that list is checked to be
        # a field the framework's base class actually declares.
        from heat_flow.models import HeatFlow

        from project.ghfdb.constants import CHILD_COLUMNS, PARENT_COLUMNS
        from project.ghfdb.models import GHFDBChild

        published_names = set(CHILD_COLUMNS) | set(PARENT_COLUMNS)
        annotation_keys = set(
            GHFDBChild.objects.as_ghfdb_flat().query.annotations.keys()
        )

        # FS-006 US-1 scenario 1: an annotation is prefixed only when the published name
        # collides with a field the base class (Measurement, via HeatFlow)
        # already declares.
        collision_list = {"site_name": "name"}
        for annotation_key, published_name in collision_list.items():
            assert annotation_key in annotation_keys
            assert published_name not in annotation_keys, (
                f"{published_name!r} is meant to collide and be renamed to "
                f"{annotation_key!r}, but both keys are present"
            )
            assert hasattr(HeatFlow, published_name), (
                f"{annotation_key!r} is on the collision list for "
                f"{published_name!r}, but HeatFlow does not declare that "
                "field"
            )

        # Annotations with no published-column counterpart at all: the
        # site geography columns FS-006 keeps outside the published shape,
        # added here only to support admin filtering.
        internal_only_annotations = {
            "site_country",
            "site_region",
            "site_continent",
            "site_domain",
        }

        unaccounted = (
            annotation_keys
            - published_names
            - set(collision_list)
            - internal_only_annotations
        )
        assert not unaccounted, f"unexplained annotation keys: {sorted(unaccounted)}"


class TestGHFDBParentManager:
    # ``GHFDBParentManager``'s default scoping .

    @pytest.mark.django_db
    def test_scope_survives_filtering_ordering_counting_slicing_and_chaining(
        self, published_chain, unpublished_chain
    ):
        # FS-006 US-2 scenario 4: the published-only restriction holds after each
        # operation, and after two chained together.
        from project.ghfdb.models import GHFDBParent

        unpublished_pk = unpublished_chain.parent.pk

        assert unpublished_pk not in set(
            GHFDBParent.objects.filter(pk__gt=0).values_list("pk", flat=True)
        )
        assert unpublished_pk not in set(
            GHFDBParent.objects.order_by("pk").values_list("pk", flat=True)
        )
        assert GHFDBParent.objects.count() == 1
        assert unpublished_pk not in {
            record.pk for record in GHFDBParent.objects.all()[:10]
        }
        assert unpublished_pk not in set(
            GHFDBParent.objects.filter(pk__gt=0)
            .order_by("pk")
            .values_list("pk", flat=True)
        )


class TestParentFlattening:
    # ``GHFDBParentQuerySet.as_ghfdb_flat()``'s scalar annotation set (FS-006).

    # The one published PARENT_COLUMNS entry reached only through a many-to-many
    # relation: annotating it with F() would return one row per value, so it is
    # prefetched alongside the determinations instead.
    MANY_VALUED_PARENT_COLUMNS = frozenset({"explo_purpose"})

    # FS-006 US-2 scenario 1: the published ``name`` column collides with a field the
    # framework's base class declares, so it is annotated under a distinct
    # key. Every other PARENT_COLUMNS entry keeps its published name.
    COLLIDING_PARENT_COLUMNS = {"name": "site_name"}

    @pytest.mark.django_db
    def test_every_scalar_published_parent_column_resolves_on_every_row(
        self, sites_by_contribution
    ):
        # FS-006 US-2 scenario 1: every PARENT_COLUMNS entry other than the one
        # many-valued column is readable, without error.
        from project.ghfdb.constants import PARENT_COLUMNS
        from project.ghfdb.models import GHFDBParent

        scalar_columns = [
            column
            for column in PARENT_COLUMNS
            if column not in self.MANY_VALUED_PARENT_COLUMNS
        ]

        records = list(GHFDBParent.objects.as_ghfdb_flat())
        assert len(records) == len(sites_by_contribution)

        for record in records:
            for column in scalar_columns:
                accessor = self.COLLIDING_PARENT_COLUMNS.get(column, column)
                getattr(record, accessor)

    @pytest.mark.django_db
    def test_query_count_is_equal_at_two_row_counts(
        self, constant_query_count, published_chains
    ):
        from project.ghfdb.models import GHFDBParent

        def call():
            list(GHFDBParent.objects.as_ghfdb_flat())

        constant_query_count(published_chains, call)

    @pytest.mark.django_db
    def test_the_colliding_site_name_is_annotated_distinctly(self, published_chain):
        # FS-006 US-2 scenario 1: the published ``name`` column is annotated under a
        # distinct name because the framework's base class declares ``name``, and the
        # published name is restored at the surface that presents it.
        from heat_flow.models import ParentHeatFlow

        from project.ghfdb.models import GHFDBParent

        parent = published_chain.parent
        record = GHFDBParent.objects.as_ghfdb_flat().get(pk=parent.pk)

        assert hasattr(ParentHeatFlow, "name")
        assert record.site_name == parent.sample.name

    @pytest.mark.django_db
    def test_a_column_that_does_not_collide_keeps_its_published_name(
        self, published_chain
    ):
        # FS-006 US-2 scenario 1: elevation is annotated as ``elevation``, not under a
        # prefix. The rule is only readable if a non-colliding case is pinned alongside
        # a colliding one.
        from project.ghfdb.models import GHFDBParent

        site = published_chain.parent.sample
        site.elevation = 123.0
        site.save(update_fields=["elevation"])

        record = GHFDBParent.objects.as_ghfdb_flat().get(pk=published_chain.parent.pk)

        assert getattr(record.elevation, "magnitude", record.elevation) == 123.0


class TestParentCounts:
    @pytest.mark.django_db
    def test_counts_are_correct_for_all_some_and_no_contributing_determinations(
        self, sites_by_contribution
    ):
        # FS-006 US-2 scenario 2: the counts are correct across the four contribution
        # shapes the scenario names.
        from project.ghfdb.models import GHFDBParent

        records = {
            record.pk: record for record in GHFDBParent.objects.with_child_counts()
        }

        all_contributing = sites_by_contribution["all_contributing"]
        some_contributing = sites_by_contribution["some_contributing"]
        none_contributing = sites_by_contribution["none_contributing"]

        assert records[all_contributing.pk].total_children == 2
        assert records[all_contributing.pk].relevant_children == 2

        assert records[some_contributing.pk].total_children == 2
        assert records[some_contributing.pk].relevant_children == 1

        assert records[none_contributing.pk].total_children == 2
        assert records[none_contributing.pk].relevant_children == 0

    @pytest.mark.django_db
    def test_a_site_with_no_determinations_counts_zero_rather_than_empty(
        self, sites_by_contribution
    ):
        # FS-006 US-2 scenario 2: the distinction between a count of zero and a null is
        # the assertion.
        from project.ghfdb.models import GHFDBParent

        no_determinations = sites_by_contribution["no_determinations"]
        record = GHFDBParent.objects.with_child_counts().get(pk=no_determinations.pk)

        assert record.total_children == 0
        assert record.relevant_children == 0
        assert record.total_children is not None
        assert record.relevant_children is not None

    @pytest.mark.django_db
    def test_query_count_is_equal_at_two_row_counts(
        self, constant_query_count, published_chains
    ):
        from project.ghfdb.models import GHFDBParent

        def call():
            list(GHFDBParent.objects.with_child_counts())

        constant_query_count(published_chains, call)


class TestParentChildAttachment:
    @pytest.mark.django_db
    def test_reading_each_sites_determinations_costs_no_query_per_site(
        self, django_assert_num_queries, published_chains
    ):
        # FS-006 US-2 scenario 3: iterating every site's determinations after evaluation
        # costs no query per site.
        from project.ghfdb.models import GHFDBParent

        published_chains(2)
        records = list(GHFDBParent.objects.with_children())
        assert len(records) == 2

        with django_assert_num_queries(0):
            for record in records:
                list(record.children.all())

    @pytest.mark.django_db
    def test_query_count_is_equal_at_two_row_counts(
        self, constant_query_count, published_chains
    ):
        from project.ghfdb.models import GHFDBParent

        def call():
            records = list(GHFDBParent.objects.with_children())
            for record in records:
                list(record.children.all())

        constant_query_count(published_chains, call)


class TestParentPublishedColumns:
    @pytest.mark.django_db
    def test_every_published_parent_column_resolves_on_the_complete_row(
        self, sites_by_contribution
    ):
        # FS-006 US-2 scenario 1: every PARENT_COLUMNS entry — scalar and the one
        # many-valued column — is readable on the row after flattening and attachment
        # together, since the many-valued column cannot be annotated.
        from project.ghfdb.constants import PARENT_COLUMNS
        from project.ghfdb.models import GHFDBParent

        collision = TestParentFlattening.COLLIDING_PARENT_COLUMNS
        all_contributing = sites_by_contribution["all_contributing"]

        record = (
            GHFDBParent.objects.as_ghfdb_flat()
            .with_children()
            .get(pk=all_contributing.pk)
        )

        for column in PARENT_COLUMNS:
            if column == "explo_purpose":
                purposes = list(record.sample.heatflowsite.explo_purpose.all())
                assert len(purposes) == 2
            else:
                getattr(record, collision.get(column, column))


# GHFDBParent proxy queryset tests


class TestGHFDBParentQuerySet:
    @pytest.mark.django_db
    def test_parent_with_child_counts_correctness(self, heat_flow_chain):
        # FS-006 US-2 scenario 2: total_children and relevant_children counts must be
        # correct. The heat_flow_chain fixture creates exactly 1 HeatFlow child;
        # is_relevant defaults to True on HeatFlow, so relevant_children should also be
        # 1.
        from project.ghfdb.models import GHFDBParent

        heat_flow_chain.is_relevant = True
        heat_flow_chain.save(update_fields=["is_relevant"])

        parent = GHFDBParent.objects.with_child_counts().get(
            pk=heat_flow_chain.parent.pk
        )
        assert parent.total_children == 1
        assert parent.relevant_children == 1

    @pytest.mark.django_db
    def test_parent_queryset_standard_operations(self, heat_flow_chain):
        from project.ghfdb.models import GHFDBParent

        qs = GHFDBParent.objects.all()
        assert qs.count() >= 1
        assert qs.filter(pk=heat_flow_chain.parent.pk).count() == 1
        assert len(list(qs.order_by("pk"))) >= 1

    def test_parent_queryset_and_manager_expose_as_ghfdb_flat(self):
        from project.ghfdb.managers import GHFDBParentManager, GHFDBParentQuerySet

        assert hasattr(GHFDBParentQuerySet, "as_ghfdb_flat")
        assert callable(GHFDBParentQuerySet.as_ghfdb_flat)
        assert hasattr(GHFDBParentManager, "as_ghfdb_flat")

    @pytest.mark.django_db
    def test_parent_queryset_flat_annotation_keys_match_ghfdb_columns(self):
        from project.ghfdb.models import GHFDBParent

        qs = GHFDBParent.objects.none().as_ghfdb_flat()
        annotations = qs.query.annotations
        for key in (
            "q",
            "q_uncertainty",
            "site_name",
            "lat_NS",
            "long_EW",
            "elevation",
        ):
            assert key in annotations, key


# Queryset scoping tests — FS-006 US-1 scenario 6, US-2 scenario 4


class TestGHFDBManagerScoping:
    @pytest.mark.django_db
    def test_ghfdb_child_manager_excludes_null_ghfdb_id(self, heat_flow_chain):
        from project.ghfdb.models import GHFDBChild

        non_ghfdb = HeatFlowFactory(
            dataset=heat_flow_chain.dataset,
            sample=heat_flow_chain.sample,
            name="Non-GHFDB Child",
            value=50.0,
            parent=heat_flow_chain.parent,
        )
        assert non_ghfdb.ghfdb_id is None

        ghfdb_pks = set(GHFDBChild.objects.values_list("pk", flat=True))
        assert heat_flow_chain.pk in ghfdb_pks, (
            "Published GHFDB child must appear in default queryset"
        )
        assert non_ghfdb.pk not in ghfdb_pks, (
            "Non-GHFDB child (ghfdb_id=None) must be excluded"
        )

    @pytest.mark.django_db
    def test_ghfdb_parent_manager_excludes_null_ghfdb_id(self, heat_flow_chain):
        from project.ghfdb.models import GHFDBParent

        # One parent-per-site constraint prevents reusing the chain site.
        other_site = HeatFlowSiteFactory(
            dataset=heat_flow_chain.dataset,
            name="Non-GHFDB Site",
            country="Germany",
            continent="Europe",
            environment_id=term(GEOGRAPHIC_ENVIRONMENT, "onshore-continental"),
        )
        non_ghfdb_parent = ParentHeatFlowFactory(
            dataset=heat_flow_chain.dataset,
            sample=other_site,
            name="Non-GHFDB Parent",
            value=55.0,
        )
        assert non_ghfdb_parent.ghfdb_id is None

        ghfdb_parent_pks = set(GHFDBParent.objects.values_list("pk", flat=True))
        assert heat_flow_chain.parent.pk in ghfdb_parent_pks, (
            "Published GHFDB parent must appear in default queryset"
        )
        assert non_ghfdb_parent.pk not in ghfdb_parent_pks, (
            "Non-GHFDB parent (ghfdb_id=None) must be excluded"
        )


PUBLISHED_STRUCTURE_PAGE = (
    pathlib.Path(__file__).parents[2]
    / "docs"
    / "data_models"
    / "published-structure.md"
)


class TestPublishedStructurePage:
    def test_the_page_exists_and_is_in_the_navigation(self):
        assert PUBLISHED_STRUCTURE_PAGE.exists()
        index = (PUBLISHED_STRUCTURE_PAGE.parent / "index.md").read_text()
        assert "published-structure" in index

    def test_it_names_every_public_queryset_method_this_feature_defines(self):
        # Read from the modules, so a method added or renamed without a documentation
        # change fails here.
        import inspect

        from project.ghfdb.managers import GHFDBChildQuerySet, GHFDBParentQuerySet

        page = PUBLISHED_STRUCTURE_PAGE.read_text()
        for queryset in (GHFDBChildQuerySet, GHFDBParentQuerySet):
            for name, member in inspect.getmembers(queryset, inspect.isfunction):
                if name.startswith("_") or member.__module__ != queryset.__module__:
                    continue
                assert f"{name}()" in page, f"{queryset.__name__}.{name}() undocumented"

    def test_it_names_the_two_corrected_column_spellings(self):
        # The page is where a curator finds out why the header they know is not the
        # header they see.
        page = PUBLISHED_STRUCTURE_PAGE.read_text()
        for corrected in ("tc_pT_function", "Ref_IGSN"):
            assert corrected in page

    def test_it_names_the_columns_that_are_always_empty(self):
        # ``Ref_IGSN`` moved out of this group — it now resolves through the interval's
        # sample identifier relationship.
        page = PUBLISHED_STRUCTURE_PAGE.read_text()
        for empty in ("publication_reference", "data_reference"):
            assert empty in page
