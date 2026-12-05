export function ModelAvailabilityNotice() {
  return <div className="api-alert" role="status">
    <strong>No trained model result is available</strong>
    <span>No genuine trained XGBoost artifact is present, so the application shows no model predictions, rankings, or evaluation metrics. Training and evaluation remain subject to the existing indication-specific readiness gates.</span>
  </div>
}
