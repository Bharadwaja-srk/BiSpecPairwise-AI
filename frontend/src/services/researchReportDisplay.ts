import type { ResearchClaim, ResearchResponse } from './api.ts'

export type ResearchReportData = Omit<ResearchResponse, 'persistence' | 'created_at'>
  & Partial<Pick<ResearchResponse, 'persistence' | 'created_at'>>

export interface DisplayClaim extends ResearchClaim {
  validation_label: string
  validation_state: 'verified' | 'unverified' | 'hypothesis' | 'inference'
}

export interface DisplaySection {
  id: string
  title: string
  content: string
}

function asRecord(value: unknown): Record<string, unknown> | null {
  return value !== null && typeof value === 'object' && !Array.isArray(value)
    ? value as Record<string, unknown>
    : null
}

function strings(value: unknown): string[] {
  return Array.isArray(value) ? value.filter((item): item is string => typeof item === 'string') : []
}

export function classifyResearchClaim(claim: ResearchClaim): Pick<DisplayClaim, 'validation_label' | 'validation_state'> {
  const nature = claim.nature ?? 'evidence'
  const status = claim.support_status?.toLowerCase() ?? ''
  const statusSuffix = status && status !== 'verified' ? ` · ${status.replaceAll('_', ' ')}` : ''

  if (nature === 'hypothesis') {
    return { validation_label: `Hypothesis${statusSuffix}`, validation_state: 'hypothesis' }
  }
  if (status === 'verified') {
    return nature === 'inference'
      ? { validation_label: 'Citation verified · inference', validation_state: 'verified' }
      : { validation_label: 'Citation verified', validation_state: 'verified' }
  }
  if (nature === 'inference' && !status) {
    return { validation_label: 'Inference · not citation-verified', validation_state: 'inference' }
  }
  const natureLabel = nature === 'inference' ? 'Unverified inference' : 'Unverified claim'
  const reason = statusSuffix || ' · validation not reported'
  return { validation_label: `${natureLabel}${reason}`, validation_state: 'unverified' }
}

export function buildResearchReportDisplay(
  report: ResearchReportData,
  citationValidationOverride?: Record<string, unknown> | null,
) {
  const metadata = report.generation_metadata ?? {}
  const validation = citationValidationOverride
    ?? report.citation_validation
    ?? asRecord(metadata.validation)
  const citationExistence = asRecord(validation?.citation_existence)
  const unknownSources = strings(citationExistence?.unknown_source_ids)
  const validationWarnings = strings(validation?.warnings)
  const claims: DisplayClaim[] = report.claims_and_citations.map((claim) => ({
    ...claim,
    ...classifyResearchClaim(claim),
  }))
  const problemClaims = claims.filter((claim) =>
    ['unsupported', 'quote_mismatch', 'quote_missing', 'unknown_source'].includes(
      claim.support_status?.toLowerCase() ?? '',
    ),
  )
  const warning = validation?.status === 'warnings'
    || unknownSources.length > 0
    || problemClaims.length > 0
    || validationWarnings.length > 0
  const warningDetails = [
    ...(validation?.status === 'warnings' ? ['Citation validation returned warnings.'] : []),
    ...(unknownSources.length ? [`Unknown source IDs: ${unknownSources.join(', ')}`] : []),
    ...problemClaims.map((claim) => {
      const status = claim.support_status?.replaceAll('_', ' ') ?? 'unverified'
      const detail = claim.support_detail?.trim()
      return `${status}${detail ? `: ${detail}` : `: ${claim.claim}`}`
    }),
    ...validationWarnings,
  ]

  const sections: DisplaySection[] = [
    { id: 'executive-summary', title: 'Executive summary', content: report.final_summary },
    { id: 'supporting-evidence', title: 'Supporting evidence', content: report.evidence_summary ?? '' },
    { id: 'biological-rationale', title: 'Biological rationale', content: report.biological_rationale ?? '' },
    { id: 'mechanism', title: 'Mechanism', content: report.mechanism ?? '' },
    { id: 'clinical-evidence', title: 'Clinical evidence', content: report.clinical_evidence ?? '' },
    { id: 'safety-considerations', title: 'Safety considerations', content: report.safety_considerations ?? '' },
  ].filter((section): section is DisplaySection => typeof section.content === 'string' && section.content.trim().length > 0)

  return {
    query: report.query,
    indication: report.cancer_type || 'Not specified',
    targetPair: report.target_pair ?? null,
    provider: report.provider || (typeof metadata.provider === 'string' ? metadata.provider : 'Not reported'),
    model: report.model || (typeof metadata.model === 'string' ? metadata.model : 'Not reported'),
    sourceCount: report.supporting_sources.length,
    sections,
    limitations: report.limitations,
    sources: report.supporting_sources,
    claims,
    citationStatus: typeof validation?.status === 'string' ? validation.status : 'Not reported',
    citationValidation: validation,
    citationWarning: warning,
    citationWarningDetails: warningDetails,
    hasMlPrediction: report.ml_prediction_interpretation != null && report.prediction_information != null,
    mlPredictionInterpretation: report.ml_prediction_interpretation,
    predictionInformation: report.prediction_information,
  }
}
