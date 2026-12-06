import type { PatientExpressionRecord } from './api.ts'

export type PatientChartRow = { group: string } & Record<string, string | number | null>

export function filterExpressionGroups(
  records: PatientExpressionRecord[],
  groupId: string,
): PatientExpressionRecord[] {
  return groupId === 'all' ? records : records.filter((record) => record.biological_group_id === groupId)
}

/** Convert backed patient or source-sample summaries to chart data; missing values stay absent. */
export function buildPatientExpressionChartRows(records: PatientExpressionRecord[]): PatientChartRow[] {
  return records.map((record) => {
    const row: PatientChartRow = { group: record.biological_group_id }
    for (const measurement of record.target_expression) {
      if (typeof measurement.group_mean_log1p === 'number') {
        row[`${measurement.gene}_group`] = measurement.group_mean_log1p
      } else {
        row[`${measurement.gene}_tumor`] = measurement.tumor_mean_log1p
      }
      if (measurement.reference_mean_log1p !== null) {
        row[`${measurement.gene}_reference`] = measurement.reference_mean_log1p
      }
    }
    return row
  })
}
