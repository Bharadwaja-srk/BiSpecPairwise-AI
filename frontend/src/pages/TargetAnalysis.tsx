import { ExpressionAnalysis } from './ExpressionAnalysis.tsx'
import type { Indication } from '../services/api.ts'

interface Props {
  indication: Indication
}

/** The approved exploratory page reads RNA measurements; it does not request ML ranking. */
export function TargetAnalysis({ indication }: Props) {
  return <ExpressionAnalysis key={indication} indication={indication} mode="target-pair" />
}
