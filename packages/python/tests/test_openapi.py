"""The OpenAPI file describes what the live API really accepts and returns."""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

REPO = Path(__file__).parents[3]


def load(name):
    return json.loads((REPO / name).read_text(encoding="utf-8"))


SPEC = load("spec/openapi.json")
FIXTURES = load("benchmarks/fixtures.json")
REST = [v for v in load("benchmarks/golden-vectors.json")["vectors"] if "endpoint" in v]
CASES = load("packages/contract-cases.json")["cases"]
SCHEMAS = SPEC["components"]["schemas"]


def problems(schema_name, value):
    schema = {"$ref": f"#/components/schemas/{schema_name}", "components": SPEC["components"]}
    return [e.message[:300] for e in Draft202012Validator(schema).iter_errors(value)]


@pytest.mark.parametrize("vector", REST, ids=lambda v: v["id"])
def test_recorded_live_answers_match_the_spec(vector):
    recorded = FIXTURES[vector["id"]]
    if recorded["status"] != 200:
        assert problems("ErrorResponse", recorded["response"]) == []
        return
    assert problems("CalculationRequest", {"endpoint": vector["endpoint"], **vector["params"]}) == []
    if not vector["params"].get("compact"):
        assert problems("CalculationResult", recorded["response"]) == []


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["request"]["endpoint"])
def test_sdk_requests_match_the_spec(case):
    assert problems("CalculationRequest", case["request"]) == []


def test_the_spec_refuses_what_the_api_refuses():
    moment = {"endpoint": "panchanga", "birthDate": "1990-05-15", "birthTime": "14:30",
              "birthLatitude": 40.7, "birthLongitude": -74.0}
    assert problems("CalculationRequest", moment)
    assert problems("CalculationRequest", {**moment, "birthTimezone": "America/New_York"}) == []
    assert problems("CalculationRequest", {"endpoint": "vortex", "number": 1.5})
    assert problems("CalculationRequest", {"endpoint": "destiny", "birthDate": "1990-05-15"})


def test_every_endpoint_has_one_request_and_one_answer():
    for union in ("CalculationRequest", "CalculationResult"):
        mapping = SCHEMAS[union]["discriminator"]["mapping"]
        assert len(mapping) == 17
        for endpoint, ref in mapping.items():
            assert endpoint in SCHEMAS[ref.rsplit("/", 1)[1]]["properties"]["endpoint"]["enum"]
