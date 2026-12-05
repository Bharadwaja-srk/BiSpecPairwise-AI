"""Validation-only clinical label infrastructure; no training integration."""

from .adapters import (
    ADAPTERS,
    AdapterStatus,
    DatasetLabelAdapterResult,
    adapt_all_datasets,
    adapt_dataset_labels,
)
from .comparisons import (
    ComparisonCollectionValidation,
    ComparisonValidation,
    validate_comparison_collection,
    validate_pairwise_comparison,
)
from .independence import IndependenceReport, audit_independence
from .provenance import (
    DATASET_INDICATIONS,
    LabelValidation,
    validate_label_payload,
    validate_label_provenance,
)
from .schema import (
    ComparisonDirection,
    EndpointDefinition,
    EvidenceQuality,
    LabelOrigin,
    LabelRecord,
    LabelStatus,
    PairwiseComparisonRecord,
    ProvenanceStatus,
    canonical_target_pair,
)

__all__ = [
    "ADAPTERS", "AdapterStatus", "ComparisonCollectionValidation",
    "ComparisonDirection", "ComparisonValidation", "DATASET_INDICATIONS",
    "DatasetLabelAdapterResult", "EndpointDefinition", "EvidenceQuality",
    "IndependenceReport", "LabelOrigin", "LabelRecord", "LabelStatus",
    "LabelValidation", "PairwiseComparisonRecord", "ProvenanceStatus",
    "adapt_all_datasets", "adapt_dataset_labels", "audit_independence",
    "canonical_target_pair", "validate_comparison_collection",
    "validate_label_payload", "validate_label_provenance",
    "validate_pairwise_comparison",
]
