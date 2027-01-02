"""The published vocabularies the heat flow fields draw their terms from.

The IHFC vocabularies are published by ihfc-iugg/controlled-vocabularies under
``https://w3id.org/ihfc-iugg/vocabularies/``. The portal's concepts are those of one
revision of that repository, ``CATALOGUE_REVISION``, and
``manage.py sync_vocabularies`` reads each vocabulary's Turtle file from that revision.
The published site has since renamed vocabularies and concepts that the portal's
records, quality scheme and upload templates still use, so reading it would leave them
pointing at concepts that no longer exist.

A field stores a term as the address of its concept. The text a person or an upload
template writes for a term is its label or its identifier, the last part of its address,
which is the key the GHFDB templates use.
"""

from controlled_vocabularies.fields import Vocabulary
from controlled_vocabularies.models import Record
from django.utils.translation import gettext_lazy as _

#: The address every IHFC vocabulary is published under.
IHFC = "https://w3id.org/ihfc-iugg/vocabularies"

#: The revision of ihfc-iugg/controlled-vocabularies the portal's concepts come from.
CATALOGUE_REVISION = "b3f0b870393b79d7e1e391c95d961ad9d70f85bb"

#: Where each vocabulary's Turtle file is read from, with the vocabulary's slug added.
CATALOGUE_SOURCE = (
    "https://raw.githubusercontent.com/ihfc-iugg/controlled-vocabularies/"
    f"{CATALOGUE_REVISION}/vocabularies"
)


def ihfc_vocabulary(slug: str) -> Vocabulary:
    """Name an IHFC vocabulary by its slug, read in Turtle from the pinned revision.

    Args:
        slug: The vocabulary's slug, the last part of its address.

    Returns:
        The vocabulary.
    """
    uri = f"{IHFC}/{slug}"
    return Vocabulary(uri, source=f"{CATALOGUE_SOURCE}/{slug}.ttl")


HEAT_FLOW_METHOD = ihfc_vocabulary("heat-flow-method")
PROBE_TYPE = ihfc_vocabulary("heat-flow-probe")
GEOGRAPHIC_ENVIRONMENT = ihfc_vocabulary("geographic-environment")
EXPLORATION_METHOD = ihfc_vocabulary("exploration-method")
EXPLORATION_PURPOSE = ihfc_vocabulary("exploration-purpose")
TEMPERATURE_METHOD = ihfc_vocabulary("temperature-method")
TEMPERATURE_CORRECTION = ihfc_vocabulary("temperature-correction")
CONDUCTIVITY_SOURCE = ihfc_vocabulary("conductivity-source")
CONDUCTIVITY_METHOD = ihfc_vocabulary("conductivity-method")
CONDUCTIVITY_LOCATION = ihfc_vocabulary("conductivity-location")
CONDUCTIVITY_SATURATION = ihfc_vocabulary("conductivity-saturation")
CONDUCTIVITY_PT_CONDITIONS = ihfc_vocabulary("conductivity-condition")
CONDUCTIVITY_STRATEGY = ihfc_vocabulary("conductivity-strategy")
CONDUCTIVITY_PT_FUNCTION = ihfc_vocabulary("conductivity-pt-function")
HEAT_FLOW_CORRECTION = ihfc_vocabulary("heat-flow-correction")

#: The identifier of the concept a vocabulary offers for a value nobody recorded.
UNSPECIFIED = "unspecified"

#: The collections of temperature methods that may be recorded at the top and at the
#: bottom of an interval. The bottom does not accept the surface.
TEMPERATURE_METHOD_TOP = f"{TEMPERATURE_METHOD.uri}/top"
TEMPERATURE_METHOD_BOTTOM = f"{TEMPERATURE_METHOD.uri}/bottom"


def term(vocabulary: Vocabulary, identifier: str) -> str:
    """Return the address of one of a vocabulary's concepts.

    Args:
        vocabulary: The vocabulary.
        identifier: The concept's identifier, the last part of its address.

    Returns:
        The concept's address.
    """
    return f"{vocabulary.uri}/{identifier}"


def identifier(concept: Record) -> str:
    """Return a concept's identifier, the last part of its address.

    Args:
        concept: The concept.

    Returns:
        The identifier, such as ``log-equilibrium``.
    """
    return concept.uri.rsplit("/", 1)[-1]


def member_uris(vocabulary: Vocabulary, collection: str) -> list[str]:
    """Return the addresses of a collection's members.

    Args:
        vocabulary: The vocabulary the collection belongs to.
        collection: The collection's address.

    Returns:
        The members' addresses. A collection that is not loaded has none.
    """
    held = Record.objects.filter(
        scheme__uri=vocabulary.uri, uri=collection, type__in=Record.COLLECTION_TYPES
    ).first()
    return held.member_uris() if held else []


def concepts(vocabulary: Vocabulary, collection: str | None = None):
    """Return the concepts the portal has loaded for a vocabulary.

    Args:
        vocabulary: The vocabulary.
        collection: The address of one of its collections, to keep only the members. A
            collection that is not loaded has no members.

    Returns:
        A queryset of its concepts.
    """
    found = Record.objects.filter(scheme__uri=vocabulary.uri, type=Record.Type.CONCEPT)
    if collection is not None:
        found = found.filter(uri__in=member_uris(vocabulary, collection))
    return found.order_by("pref_label")


def choices(vocabulary: Vocabulary) -> list[tuple[str, str]]:
    """Return a vocabulary's concepts as ``(address, label)`` pairs.

    Args:
        vocabulary: The vocabulary.

    Returns:
        One pair per concept, in label order.
    """
    return [(concept.uri, concept.display_label()) for concept in concepts(vocabulary)]


def normalize_vocab_token(raw: str) -> str:
    """Strip surrounding square brackets and lowercase a vocabulary token (FS-001 US-9).

    GHFDB upload templates wrap vocabulary cell values in square brackets,
    e.g. '[Onshore (continental)]'. This helper normalises such tokens so they
    match a concept's label or identifier, compared in lower case.
    The caller should preserve the original raw value for error messages.

    Whitespace is stripped on both sides of the brackets, not just inside
    them. Real submissions carry cells like ``' [unspecified]'`` — a leading
    space defeats a bare ``strip("[]")``, because the first character is not
    a bracket and stripping stops there.

    Args:
        raw: The text as it was typed or written in the cell.

    Returns:
        The token without brackets, lowercased.
    """
    return raw.strip().strip("[]").strip().lower()


def lookup(vocabulary: Vocabulary, collection: str | None = None) -> dict[str, Record]:
    """Map every name of a vocabulary's concepts, in lower case, to the concept.

    A concept is known by its label, its identifier, its alternative labels and the
    hidden labels the upload template writes for it. An alternative label keeps a
    spelling the vocabulary has since changed, such as "Boot-strapping method". A label
    or an identifier outranks a hidden label that happens to spell the same, and a
    hidden label outranks an alternative label.

    Args:
        vocabulary: The vocabulary.
        collection: The address of one of its collections, to name only the members.

    Returns:
        The concepts by each of their names in lower case.
    """
    found = list(concepts(vocabulary, collection))

    def by(predicate: str) -> dict[str, Record]:
        return {
            normalize_vocab_token(entry["@value"]): concept
            for concept in found
            for entry in concept.values(predicate)
            if "@value" in entry
        }

    by_label = {concept.display_label().lower(): concept for concept in found}
    by_identifier = {identifier(concept).lower(): concept for concept in found}
    return {
        **by("skos:altLabel"),
        **by("skos:hiddenLabel"),
        **by_label,
        **by_identifier,
    }


def slug(vocabulary: Vocabulary) -> str:
    """Return the last part of a vocabulary's address, which names it in messages.

    Args:
        vocabulary: The vocabulary.

    Returns:
        The slug, such as ``geographic-environment``.
    """
    return vocabulary.uri.rstrip("/").rsplit("/", 1)[-1]


def resolve_term(
    vocabulary: Vocabulary, text, collection: str | None = None
) -> Record | None:
    """Read one vocabulary term from the text a person or a file wrote for it.

    A label or an identifier is accepted, in any case, with or without square brackets.

    Args:
        vocabulary: The vocabulary.
        text: The text to read.
        collection: The address of one of its collections, to accept only the members.

    Returns:
        The concept, or ``None`` for blank text and for ``unspecified``.

    Raises:
        ValueError: If the text names no term of the vocabulary.
    """
    token = normalize_vocab_token(text or "")
    if token in ("", UNSPECIFIED):
        return None
    terms = lookup(vocabulary, collection)
    concept = terms.get(token)
    if concept is None:
        raise ValueError(
            _(
                "Invalid value '%(val)s' for %(vocab)s vocabulary. Valid options are: %(opts)s"
            )
            % {
                "val": text,
                "vocab": slug(vocabulary),
                "opts": sorted(
                    concept.display_label().lower()
                    for concept in concepts(vocabulary, collection)
                ),
            }
        )
    return concept


def resolve_terms(vocabulary: Vocabulary, text, collection: str | None = None):
    """Read several vocabulary terms from semicolon-separated text.

    Each token is read as ``resolve_term`` reads one, except that ``unspecified`` names the
    vocabulary's own concept when it has one and is dropped when it has none.

    Args:
        vocabulary: The vocabulary.
        text: The text to read.
        collection: The address of one of its collections, to accept only the members.

    Returns:
        The vocabulary's concepts the tokens name, as a queryset. Blank text gives none.

    Raises:
        ValueError: If any token names no term of the vocabulary; the message names each.
    """
    terms = lookup(vocabulary, collection)
    tokens = [token.strip() for token in str(text or "").split(";") if token.strip()]
    matched, unknown = [], []
    for token in tokens:
        concept = terms.get(normalize_vocab_token(token))
        if concept is not None:
            matched.append(concept.uri)
        elif normalize_vocab_token(token) != UNSPECIFIED:
            unknown.append(token)
    if unknown:
        raise ValueError(
            _(
                "The following values are not part of the %(vocab)s vocabulary: %(invalid)s"
            )
            % {"vocab": slug(vocabulary), "invalid": unknown}
        )
    return concepts(vocabulary, collection).filter(uri__in=matched)
