# The portal's own applications must have no unrecorded model changes.

import importlib
import os
import subprocess
import sys
from io import StringIO

import psycopg2
import pytest
from django.conf import settings
from django.core.management import call_command
from django.test import override_settings

PROJECT_APPS = ["heat_flow", "ghfdb", "review"]


class TestMigrationState:
    @pytest.mark.django_db
    # The suite runs with --nomigrations, which points every app at a stub
    # module. Restore the real ones so the comparison has something to
    # compare against.
    @override_settings(MIGRATION_MODULES={})
    def test_no_unrecorded_model_changes(self):
        out = StringIO()
        try:
            call_command(
                "makemigrations",
                *PROJECT_APPS,
                check=True,
                dry_run=True,
                verbosity=1,
                stdout=out,
            )
        except SystemExit:
            pytest.fail(
                "Model changes have no migration. Run "
                f"`python manage.py makemigrations {' '.join(PROJECT_APPS)}`."
                f"\n{out.getvalue()}"
            )


class TestGHFDBProxyMigrations:
    # FS-006 Behaviour, "The two proxies": the migrations recording the GHFDB proxies
    # touch no table. A proxy model adds no table, so an ``AddField``, ``AlterField`` or
    # ``RemoveField`` operation in either migration would be the defect.

    def test_the_initial_migration_is_a_bare_proxy_create_model(self):
        import importlib

        from django.db import migrations

        module = importlib.import_module("project.ghfdb.migrations.0002_initial")
        operations = module.Migration.operations

        assert len(operations) == 1
        operation = operations[0]
        assert isinstance(operation, migrations.CreateModel)
        assert operation.name == "GHFDB"
        assert operation.fields == []
        assert operation.options.get("proxy") is True

    def test_the_child_and_parent_migration_touches_no_column(self):
        import importlib

        from django.db import migrations

        module = importlib.import_module(
            "project.ghfdb.migrations.0003_child_and_parent_proxies"
        )
        operations = module.Migration.operations

        forbidden = (migrations.AddField, migrations.AlterField, migrations.RemoveField)
        assert not any(isinstance(operation, forbidden) for operation in operations)

    def test_the_child_and_parent_are_bare_proxies(self):
        import importlib

        from django.db import migrations

        module = importlib.import_module(
            "project.ghfdb.migrations.0003_child_and_parent_proxies"
        )
        created = {
            operation.name: operation
            for operation in module.Migration.operations
            if isinstance(operation, migrations.CreateModel)
        }

        assert set(created) == {"GHFDBChild", "GHFDBParent"}
        for operation in created.values():
            assert operation.fields == []
            assert operation.options.get("proxy") is True


class TestMigrationsApplyToAnEmptyDatabase:
    # The migrations must actually run, not merely exist. The suite runs with
    # ``--nomigrations``, so this is the one test that applies them, to a database
    # created empty on the suite's own PostGIS server.

    HEAT_FLOW_TABLES = [
        "heat_flow_heatflowsite",
        "heat_flow_heatflowinterval",
        "heat_flow_parentheatflow",
        "heat_flow_heatflow",
        "heat_flow_thermalgradient",
        "heat_flow_intervalconductivity",
        "heat_flow_probemetadata",
        "heat_flow_heatflowcorrection",
    ]

    @pytest.mark.slow
    def test_migrations_build_every_heat_flow_table(self, empty_database):
        # The database is named through POSTGRES_*, which stack.development.env never
        # overwrites, and DATABASE_URL is dropped because it would take precedence.
        environment = {
            key: value for key, value in os.environ.items() if key != "DATABASE_URL"
        }
        result = subprocess.run(
            [sys.executable, "manage.py", "migrate", "--noinput", "-v", "0"],
            cwd=settings.BASE_DIR,
            env={
                **environment,
                "DJANGO_ENV": "development",
                "POSTGRES_HOST": empty_database["HOST"],
                "POSTGRES_PORT": str(empty_database["PORT"]),
                "POSTGRES_USER": empty_database["USER"],
                "POSTGRES_PASSWORD": empty_database["PASSWORD"],
                "POSTGRES_DB": empty_database["NAME"],
            },
            capture_output=True,
            text=True,
            timeout=900,
        )

        assert result.returncode == 0, (
            "`manage.py migrate` failed against an empty database."
            f"\n{result.stdout}\n{result.stderr}"
        )

        migrated = psycopg2.connect(
            dbname=empty_database["NAME"],
            user=empty_database["USER"],
            password=empty_database["PASSWORD"],
            host=empty_database["HOST"],
            port=empty_database["PORT"],
        )
        with migrated, migrated.cursor() as cursor:
            cursor.execute(
                "SELECT table_name FROM information_schema.tables"
                " WHERE table_schema = 'public'"
            )
            built = {row[0] for row in cursor.fetchall()}
        migrated.close()

        missing = [table for table in self.HEAT_FLOW_TABLES if table not in built]
        assert not missing, (
            f"Migrations left these tables unbuilt: {missing}."
            f"\n{result.stdout}\n{result.stderr}"
        )


def historical_apps(migration):
    """Return the apps as they stood once *migration* of ``heat_flow`` had applied.

    A data migration reads its fields, and the vocabularies they name, from that state
    rather than from the models as they are now.
    """
    from django.db import connection
    from django.db.migrations.loader import MigrationLoader

    # The suite runs with --nomigrations, which hides the real migration modules.
    with override_settings(MIGRATION_MODULES={}):
        loader = MigrationLoader(connection)
        return loader.project_state(("heat_flow", migration)).apps


class TestIhfcIdentifierMigration:
    # The published vocabularies renamed their concepts, so every stored address and
    # every stored correction status has to follow. The test database holds the
    # published concepts, so each test first turns the few concepts it uses back into
    # the ones the release before held, then stores data under those names.

    NAME = "0009_rename_ihfc_concept_identifiers"
    MODULE = f"project.heat_flow.migrations.{NAME}"

    # (vocabulary slug then, old identifier, new identifier, vocabulary slug now)
    ONSHORE_MARINE = (
        "geographic-environments",
        "onshore_marine",
        "onshore-lake-river",
        "geographic-environment",
    )
    LOG_EQUILIBRIUM = (
        "temperature-method",
        "LOGeq",
        "log-equilibrium",
        "temperature-method",
    )
    HT_FT = ("temperature-method", "HT_FT", "HT-FT-equilibrium", "temperature-method")

    @staticmethod
    def address(slug, identifier):
        from heat_flow.vocabularies import IHFC

        return f"{IHFC}/{slug}/{identifier}"

    def release_before(self, *renamed):
        """Turn the named published concepts back into the ones held before."""
        from controlled_vocabularies.models import Record

        for slug, old, new, published in renamed:
            Record.objects.filter(uri=self.address(published, new)).update(
                uri=self.address(slug, old), slug=old
            )

    def migrate(self, direction="forwards"):
        module = importlib.import_module(self.MODULE)
        getattr(module, direction)(historical_apps(self.NAME), None)

    @pytest.mark.django_db
    def test_a_stored_single_valued_address_is_rewritten(self):
        from heat_flow.models import HeatFlowSite

        from tests.factories import HeatFlowSiteFactory

        self.release_before(self.ONSHORE_MARINE)
        site = HeatFlowSiteFactory(
            environment_id=self.address("geographic-environments", "onshore_marine"),
            explo_purpose=[],
        )

        self.migrate()

        stored = HeatFlowSite.objects.get(pk=site.pk).environment_id
        assert stored == self.address("geographic-environments", "onshore-lake-river")

    @pytest.mark.django_db
    def test_stored_many_valued_addresses_are_rewritten(self):
        from controlled_vocabularies.models import Record

        from tests.factories import ThermalGradientFactory

        self.release_before(self.LOG_EQUILIBRIUM, self.HT_FT)
        old = Record.objects.filter(
            uri__in=[
                self.address(*self.LOG_EQUILIBRIUM[:2]),
                self.address(*self.HT_FT[:2]),
            ]
        )
        gradient = ThermalGradientFactory(
            method_top=old, method_bottom=[], correction_top=[], correction_bottom=[]
        )

        self.migrate()

        assert set(gradient.method_top.values_list("uri", flat=True)) == {
            self.address("temperature-method", "log-equilibrium"),
            self.address("temperature-method", "HT-FT-equilibrium"),
        }

    @pytest.mark.django_db
    def test_a_stored_correction_status_is_rewritten(self):
        from heat_flow.models import HeatFlowCorrection

        from tests.factories import HeatFlowCorrectionFactory

        correction = HeatFlowCorrectionFactory(correction_type="S")
        # An update skips the check on save, which only knows the published statuses.
        HeatFlowCorrection.objects.filter(pk=correction.pk).update(
            status="present_not_corrected"
        )

        self.migrate()

        correction.refresh_from_db()
        assert correction.status == "present-uncorrected"

    @pytest.mark.django_db
    def test_an_address_that_was_not_renamed_is_left_as_it_is(self):
        from heat_flow.models import HeatFlowSite
        from heat_flow.vocabularies import EXPLORATION_METHOD, term

        from tests.factories import HeatFlowSiteFactory

        drilling = term(EXPLORATION_METHOD, "drilling")
        site = HeatFlowSiteFactory(explo_method_id=drilling, explo_purpose=[])
        site_type = site.type_id

        self.migrate()

        stored = HeatFlowSite.objects.get(pk=site.pk)
        assert (stored.explo_method_id, stored.type_id) == (drilling, site_type)

    @pytest.mark.django_db
    def test_the_old_concept_becomes_the_new_one_when_the_new_release_is_not_loaded(
        self,
    ):
        # The portal migrates before it loads the vocabularies, so the new concept does
        # not exist yet when a row is pointed at it.
        from controlled_vocabularies.models import Record

        from tests.factories import HeatFlowSiteFactory

        self.release_before(self.ONSHORE_MARINE)
        HeatFlowSiteFactory(
            environment_id=self.address("geographic-environments", "onshore_marine"),
            explo_purpose=[],
        )

        self.migrate()

        held = Record.objects.values_list("uri", flat=True)
        assert self.address("geographic-environments", "onshore-lake-river") in held
        assert self.address("geographic-environments", "onshore_marine") not in held

    @pytest.mark.django_db
    def test_the_old_concept_is_dropped_when_the_new_release_is_already_loaded(self):
        from controlled_vocabularies.models import Record

        new_address = self.address("geographic-environments", "onshore-lake-river")
        new = Record.objects.get(
            uri=self.address("geographic-environment", "onshore-lake-river")
        )
        self.release_before(self.ONSHORE_MARINE)
        new.pk = None
        new.uri = new_address
        new.save()

        self.migrate()

        old_address = self.address("geographic-environments", "onshore_marine")
        assert not Record.objects.filter(uri=old_address).exists()
        assert Record.objects.filter(uri=new_address).count() == 1

    @pytest.mark.django_db
    def test_reversing_restores_the_addresses_the_release_before_held(self):
        from heat_flow.models import HeatFlowSite

        from tests.factories import HeatFlowSiteFactory

        self.release_before(self.ONSHORE_MARINE)
        old_address = self.address("geographic-environments", "onshore_marine")
        site = HeatFlowSiteFactory(environment_id=old_address, explo_purpose=[])
        self.migrate()

        self.migrate("backwards")

        assert HeatFlowSite.objects.get(pk=site.pk).environment_id == old_address


class TestSingularVocabularyNameMigration:
    # The published vocabularies made every vocabulary name singular, which moves the
    # address of each of their concepts, renamed the bootstrap heat-flow method, and
    # renamed the AAPG and uncorrected temperature corrections. The test database holds
    # the published vocabularies, so each test first moves the vocabulary it uses back
    # to the address the release before held.

    NAME = "0010_singular_vocabulary_names"
    MODULE = f"project.heat_flow.migrations.{NAME}"

    @staticmethod
    def address(*parts):
        from heat_flow.vocabularies import IHFC

        return "/".join((IHFC, *parts))

    def release_before(self, old, new, identifiers=None):
        """Move the published vocabulary *new*, and its records, back to *old*.

        *identifiers* maps a concept's published identifier to the one it had before.
        """
        from controlled_vocabularies.models import ConceptScheme, Record

        identifiers = identifiers or {}
        ConceptScheme.objects.filter(uri=self.address(new)).update(
            uri=self.address(old), slug=old
        )
        for record in Record.objects.filter(uri__startswith=f"{self.address(new)}/"):
            published = record.uri.rsplit("/", 1)[-1]
            before = identifiers.get(published, published)
            Record.objects.filter(pk=record.pk).update(
                uri=self.address(old, before), slug=before
            )

    @staticmethod
    def store_corrections(gradient, addresses):
        """Store *addresses* as the gradient's top correction methods.

        Written through the join table, since setting the field checks each concept
        against the vocabulary the field names now.
        """
        field = type(gradient)._meta.get_field("correction_top")
        field.remote_field.through.objects.bulk_create(
            field.remote_field.through(
                **{
                    f"{field.m2m_field_name()}_id": gradient.pk,
                    f"{field.m2m_reverse_field_name()}_id": address,
                }
            )
            for address in addresses
        )

    def migrate(self, direction="forwards"):
        from django.db import connection

        module = importlib.import_module(self.MODULE)
        with connection.schema_editor() as editor:
            getattr(module, direction)(historical_apps(self.NAME), editor)

    @pytest.mark.django_db
    def test_a_stored_single_valued_address_moves_to_the_singular_name(self):
        from heat_flow.models import HeatFlowSite

        from tests.factories import HeatFlowSiteFactory

        self.release_before("geographic-environments", "geographic-environment")
        site = HeatFlowSiteFactory(
            environment_id=self.address(
                "geographic-environments", "onshore-continental"
            ),
            explo_purpose=[],
        )

        self.migrate()

        stored = HeatFlowSite.objects.get(pk=site.pk).environment_id
        assert stored == self.address("geographic-environment", "onshore-continental")

    @pytest.mark.django_db
    def test_stored_many_valued_addresses_move_to_the_singular_name(self):
        from controlled_vocabularies.models import Record

        from tests.factories import ThermalGradientFactory

        self.release_before("temperature-corrections", "temperature-correction")
        old = Record.objects.filter(
            uri__in=[
                self.address("temperature-corrections", "horner-plot"),
                self.address("temperature-corrections", "cylinder-source"),
            ]
        )
        gradient = ThermalGradientFactory(
            method_top=[], method_bottom=[], correction_top=[], correction_bottom=[]
        )
        self.store_corrections(gradient, [concept.uri for concept in old])

        self.migrate()

        assert set(gradient.correction_top.values_list("uri", flat=True)) == {
            self.address("temperature-correction", "horner-plot"),
            self.address("temperature-correction", "cylinder-source"),
        }

    RENAMED_CORRECTIONS = {"aapg-correction": "AAPG", "not-corrected": "uncorrected"}

    @pytest.mark.django_db
    def test_stored_aapg_and_uncorrected_corrections_take_their_new_identifiers(self):
        from tests.factories import ThermalGradientFactory

        self.release_before(
            "temperature-corrections",
            "temperature-correction",
            self.RENAMED_CORRECTIONS,
        )
        gradient = ThermalGradientFactory(
            method_top=[], method_bottom=[], correction_top=[], correction_bottom=[]
        )
        self.store_corrections(
            gradient,
            [
                self.address("temperature-corrections", "AAPG"),
                self.address("temperature-corrections", "uncorrected"),
            ],
        )

        self.migrate()

        assert set(gradient.correction_top.values_list("uri", flat=True)) == {
            self.address("temperature-correction", "aapg-correction"),
            self.address("temperature-correction", "not-corrected"),
        }

    @pytest.mark.django_db
    def test_corrections_already_under_the_singular_name_take_their_new_identifiers(
        self,
    ):
        # A database that followed the singular names before the corrections were
        # renamed holds the old identifiers under the new vocabulary name.
        from controlled_vocabularies.models import Record

        from tests.factories import ThermalGradientFactory

        for new, old in self.RENAMED_CORRECTIONS.items():
            Record.objects.filter(
                uri=self.address("temperature-correction", new)
            ).update(uri=self.address("temperature-correction", old), slug=old)
        gradient = ThermalGradientFactory(
            method_top=[], method_bottom=[], correction_top=[], correction_bottom=[]
        )
        self.store_corrections(
            gradient, [self.address("temperature-correction", "AAPG")]
        )

        self.migrate()

        assert list(gradient.correction_top.values_list("uri", flat=True)) == [
            self.address("temperature-correction", "aapg-correction")
        ]
        assert not Record.objects.filter(
            uri=self.address("temperature-correction", "AAPG")
        ).exists()

    @pytest.mark.django_db
    @pytest.mark.parametrize("direction", ["forwards", "backwards"])
    def test_the_tables_can_be_altered_after_the_rewrite(self, direction):
        # Going back, the migration's field changes alter these tables after the
        # rewrite, in the same transaction. PostgreSQL refuses while the rewrite's
        # foreign-key checks are still pending.
        from django.db import connection

        from tests.factories import HeatFlowSiteFactory

        self.release_before("geographic-environments", "geographic-environment")
        HeatFlowSiteFactory(
            environment_id=self.address(
                "geographic-environments", "onshore-continental"
            ),
            explo_purpose=[],
        )
        if direction == "backwards":
            self.migrate()

        self.migrate(direction)

        with connection.cursor() as cursor:
            cursor.execute(
                "ALTER TABLE heat_flow_heatflowsite"
                " ALTER COLUMN environment_id DROP DEFAULT"
            )

    @pytest.mark.django_db
    def test_reversing_restores_the_corrections_the_release_before_held(self):
        from tests.factories import ThermalGradientFactory

        self.release_before(
            "temperature-corrections",
            "temperature-correction",
            self.RENAMED_CORRECTIONS,
        )
        old = [
            self.address("temperature-corrections", "AAPG"),
            self.address("temperature-corrections", "uncorrected"),
        ]
        gradient = ThermalGradientFactory(
            method_top=[], method_bottom=[], correction_top=[], correction_bottom=[]
        )
        self.store_corrections(gradient, old)
        self.migrate()

        self.migrate("backwards")

        assert set(gradient.correction_top.values_list("uri", flat=True)) == set(old)

    @pytest.mark.django_db
    def test_a_stored_bootstrap_method_becomes_bootstrapping(self):
        from controlled_vocabularies.models import Record

        from tests.factories import HeatFlowFactory

        Record.objects.filter(
            uri=self.address("heat-flow-method", "bootstrapping")
        ).update(uri=self.address("heat-flow-method", "bootstrap"), slug="bootstrap")
        determination = HeatFlowFactory(
            method=Record.objects.filter(
                uri=self.address("heat-flow-method", "bootstrap")
            )
        )

        self.migrate()

        assert list(determination.method.values_list("uri", flat=True)) == [
            self.address("heat-flow-method", "bootstrapping")
        ]

    @pytest.mark.django_db
    def test_the_old_vocabulary_moves_when_the_new_one_is_not_loaded(self):
        # The portal migrates before it loads the vocabularies, so the vocabulary at its
        # new address does not exist yet when a row is pointed at it.
        from controlled_vocabularies.models import ConceptScheme, Record

        self.release_before("heat-flow-probes", "heat-flow-probe")

        self.migrate()

        scheme = ConceptScheme.objects.get(uri=self.address("heat-flow-probe"))
        assert scheme.slug == "heat-flow-probe"
        assert not ConceptScheme.objects.filter(
            uri=self.address("heat-flow-probes")
        ).exists()
        assert (
            Record.objects.get(uri=self.address("heat-flow-probe", "violin-bow")).scheme
            == scheme
        )
        assert not Record.objects.filter(
            uri__startswith=f"{self.address('heat-flow-probes')}/"
        ).exists()

    @pytest.mark.django_db
    def test_the_old_vocabulary_is_dropped_when_the_new_one_is_already_loaded(self):
        from controlled_vocabularies.models import ConceptScheme, Record

        from tests.factories import HeatFlowSiteFactory

        published = ConceptScheme.objects.get(uri=self.address("exploration-method"))
        drilling = Record.objects.get(
            uri=self.address("exploration-method", "drilling")
        )
        old = ConceptScheme.objects.create(
            uri=self.address("exploration-methods"),
            slug="exploration-methods",
            data=published.data,
        )
        drilling.pk = None
        drilling.uri = self.address("exploration-methods", "drilling")
        drilling.scheme = old
        drilling.save()
        site = HeatFlowSiteFactory(explo_method_id=drilling.uri, explo_purpose=[])

        self.migrate()

        site.refresh_from_db()
        assert site.explo_method_id == self.address("exploration-method", "drilling")
        assert not ConceptScheme.objects.filter(pk=old.pk).exists()
        assert not Record.objects.filter(uri=drilling.uri).exists()

    @pytest.mark.django_db
    def test_reversing_restores_the_addresses_the_release_before_held(self):
        from heat_flow.models import HeatFlowSite

        from tests.factories import HeatFlowSiteFactory

        self.release_before("geographic-environments", "geographic-environment")
        old_address = self.address("geographic-environments", "onshore-continental")
        site = HeatFlowSiteFactory(environment_id=old_address, explo_purpose=[])
        self.migrate()

        self.migrate("backwards")

        assert HeatFlowSite.objects.get(pk=site.pk).environment_id == old_address
