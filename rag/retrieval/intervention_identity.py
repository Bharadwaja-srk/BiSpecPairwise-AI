"""Evidence-backed intervention identity resolution.

Identity mappings establish molecular targets only.
They do not establish clinical efficacy, safety, approval,
or current clinical trial status.
"""

from __future__ import annotations


INTERVENTION_IDENTITIES = {
    "kn046": {
        "name": "KN046",
        "targets": ("CD274", "CTLA4"),
        "pmid": "40108113",
        "reference_url": "https://pubmed.ncbi.nlm.nih.gov/40108113/",
    },
    "volrustomig": {
        "name": "Volrustomig",
        "targets": ("PDCD1", "CTLA4"),
        "pmid": "41701940",
        "reference_url": "https://pubmed.ncbi.nlm.nih.gov/41701940/",
    },
}

INTERVENTION_ALIASES = {
    "medi5752": "volrustomig",
}


def resolve_intervention(name: str) -> dict | None:
    if not isinstance(name, str):
        return None

    key = name.strip().casefold()
    key = INTERVENTION_ALIASES.get(key, key)

    identity = INTERVENTION_IDENTITIES.get(key)

    return dict(identity) if identity else None


def resolve_registry_interventions(interventions: list) -> list:
    results = {}

    for intervention in interventions:
        if not isinstance(intervention, dict):
            continue

        if intervention.get("type") != "DRUG":
            continue

        identity = resolve_intervention(
            intervention.get("name", "")
        )

        if identity is not None:
            results[identity["name"]] = identity

    return list(results.values())
