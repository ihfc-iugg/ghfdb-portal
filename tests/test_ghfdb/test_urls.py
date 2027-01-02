import pytest
from django.urls import reverse


@pytest.mark.django_db
class TestGHFDBAPIRegistration:
    def test_the_api_index_lists_the_parent_endpoint(self, client):
        response = client.get(reverse("api:api-root"))

        assert response.status_code == 200
        assert "ghfdb/parents" in response.json()

    def test_the_schema_describes_both_parent_routes(self, client):
        response = client.get(reverse("api:api-schema"), {"format": "json"})

        assert response.status_code == 200
        paths = response.json()["paths"]
        assert "/api/v1/ghfdb/parents/" in paths
        assert "/api/v1/ghfdb/parents/{ghfdb_id}/" in paths

    def test_the_api_index_lists_the_children_endpoint(self, client):
        response = client.get(reverse("api:api-root"))

        assert response.status_code == 200
        assert "ghfdb/children" in response.json()

    def test_the_schema_describes_both_determination_shapes(self, client):
        response = client.get(reverse("api:api-schema"), {"format": "json"})

        assert response.status_code == 200
        schema = response.json()
        paths = schema["paths"]
        assert "/api/v1/ghfdb/children/" in paths
        assert "/api/v1/ghfdb/children/{ghfdb_id}/" in paths

        list_schema_ref = paths["/api/v1/ghfdb/children/"]["get"]["responses"]["200"][
            "content"
        ]["application/json"]["schema"]["$ref"]
        detail_schema_ref = paths["/api/v1/ghfdb/children/{ghfdb_id}/"]["get"][
            "responses"
        ]["200"]["content"]["application/json"]["schema"]["$ref"]

        assert list_schema_ref != detail_schema_ref

    def test_the_api_index_lists_the_flat_endpoint(self, client):
        response = client.get(reverse("api:api-root"))

        assert response.status_code == 200
        assert "ghfdb/flat" in response.json()

    def test_the_schema_describes_the_flat_routes(self, client):
        response = client.get(reverse("api:api-schema"), {"format": "json"})

        assert response.status_code == 200
        paths = response.json()["paths"]
        assert "/api/v1/ghfdb/flat/" in paths
        assert "/api/v1/ghfdb/flat/{ghfdb_id}/" in paths


@pytest.mark.django_db
class TestColumnMetadataRoute:
    def test_the_schema_describes_each_column_with_its_seven_keys(self, client):
        response = client.get(reverse("api:api-schema"), {"format": "json"})

        assert response.status_code == 200
        operation = response.json()["paths"]["/ghfdb/api/ghfdb/meta/"]["get"]
        body = operation["responses"]["200"]["content"]["application/json"]["schema"]
        column = body["additionalProperties"]
        assert set(column["properties"]) == {
            "name",
            "unit",
            "min_value",
            "max_value",
            "obligation",
            "quality_relevance",
            "domain",
        }
