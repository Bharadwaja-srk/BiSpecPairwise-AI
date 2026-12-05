import type { ResearchReportData } from './researchReportDisplay.ts'

const passage = 'The fictional example covers Target A in Demo Indication.'

export const reviewEvidenceFixture: ResearchReportData = {
  report_id: 'evidence-coverage-fixture',
  query: 'Does the example include evidence about Target A and Target B together?',
  cancer_type: 'Demo Indication',
  target_pair: { target1: 'Target A', target2: 'Target B' },
  is_test_fixture: true,
  generation_metadata: {},
  final_summary: 'This synthetic example demonstrates a gap in pair coverage.',
  limitations: ['Relevance labels are supplied for this example. The passages describe fictional data.'],
  supporting_sources: [
    { source_id: 'fixture:one', chunk_id: 'demo-a', source_title: 'Fictional source A',
      snippet: passage, indication_relevance: 'direct', target_pair_relevance: 'indirect' },
    { source_id: 'fixture:one', chunk_id: 'demo-b', source_title: 'Fictional source A',
      snippet: 'A second passage from the same fictional source lists the table headings.',
      indication_relevance: 'direct', target_pair_relevance: 'unclear' },
    { source_id: 'fixture:two', chunk_id: 'demo-c', source_title: 'Fictional source B',
      snippet: 'This example discusses Target B in a different fictional setting.',
      indication_relevance: 'indirect', target_pair_relevance: 'indirect' },
  ],
  claims_and_citations: [{
    claim: 'The fictional example names Target A in Demo Indication.',
    source_ids: ['fixture:one'],
    quotes: [{ source_id: 'fixture:one', quote: passage }],
  }],
}
