"""Test DSMS utilities"""

import pytest

mappings = [
    ("http://qudt.org/vocab/unit/PER-MilliM", "mm-1"),
    ("http://qudt.org/vocab/unit/MegaPA", "MPa"),
    ("http://qudt.org/vocab/unit/MilliM-PER-BAR", "mm/bar"),
    ("http://qudt.org/vocab/unit/MilliM-PER-BAR", "mm.bar-1"),
    ("http://qudt.org/vocab/unit/MilliM2", "mm²"),
    ("http://qudt.org/vocab/unit/DEG_C", "°C"),
]


@pytest.mark.parametrize("iri,symbol", mappings)
def test_unit_retrieval(iri, symbol) -> None:
    from data2rdf import Config
    from data2rdf.qudt.utils import _get_query_match

    config = Config()

    assert [iri] == _get_query_match(symbol, config.qudt_units)


@pytest.mark.parametrize(
    "value, expected",
    [
        ("true", True),
        ("False", False),
        ("TRUE", True),
        (True, True),
        (False, False),
    ],
)
def test_booleans_are_detected(value, expected) -> None:
    from data2rdf.models.utils import detect_datatype

    assert detect_datatype(value) == {
        "@type": "xsd:boolean",
        "@value": expected,
    }


@pytest.mark.parametrize("value", ["None", "[1, 2]", "'text'", "{}"])
def test_python_literals_are_strings_not_booleans(value) -> None:
    from data2rdf.models.utils import detect_datatype

    assert detect_datatype(value) == {"@type": "xsd:string", "@value": value}


def test_numbers_stay_numbers() -> None:
    from data2rdf.models.utils import detect_datatype

    assert detect_datatype("1")["@type"] == "xsd:integer"
    assert detect_datatype("1.5")["@type"] == "xsd:float"


@pytest.mark.parametrize("datatype", ["bool", "boolean"])
@pytest.mark.parametrize(
    "value, expected",
    [
        ("true", True),
        ("False", False),
        ("1", True),
        ("0", False),
        (1, True),
        (True, True),
        (False, False),
    ],
)
def test_an_explicit_boolean_datatype_is_xsd_boolean(
    datatype, value, expected
) -> None:
    from data2rdf.models.utils import apply_datatype

    assert apply_datatype(value, datatype) == {
        "@type": "xsd:boolean",
        "@value": expected,
    }


@pytest.mark.parametrize("value", ["yes", "2", "", None])
def test_an_invalid_boolean_is_rejected(value) -> None:
    from data2rdf.models.utils import apply_datatype

    with pytest.raises(ValueError, match="not a valid xsd:boolean"):
        apply_datatype(value, "boolean")


def test_explicit_datatypes_of_annotation_and_rdfs_properties() -> None:
    from data2rdf.models.graph import ClassTypeGraph, ValueRelationMapping

    graph = ClassTypeGraph(
        suffix="Specimen",
        annotation_properties=[
            ValueRelationMapping(
                value="true",
                relation="https://example.org/isValid",
                datatype="boolean",
            )
        ],
        object_properties=[],
        data_properties=[],
        rdfs_properties=[
            ValueRelationMapping(
                value="3",
                relation="https://example.org/count",
                datatype="integer",
            )
        ],
    )

    json_ld = graph.json_ld
    assert json_ld["https://example.org/isValid"] == {
        "@type": "xsd:boolean",
        "@value": True,
    }
    assert json_ld["https://example.org/count"] == {
        "@type": "xsd:integer",
        "@value": 3,
    }
