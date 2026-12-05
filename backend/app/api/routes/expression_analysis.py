"""Descriptive patient-level expression analysis endpoint."""

from fastapi import APIRouter, HTTPException

from app.schemas.expression_analysis import ExpressionAnalysisRequest, ExpressionAnalysisResponse
from app.services.expression_analysis import ExpressionAnalysisError, get_expression_analysis

router = APIRouter()


@router.post("/expression-analysis", response_model=ExpressionAnalysisResponse)
def expression_analysis(req: ExpressionAnalysisRequest) -> ExpressionAnalysisResponse:
    try:
        return get_expression_analysis(req.indication, req.target1, req.target2)
    except ExpressionAnalysisError as exc:
        raise HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": str(exc)}) from exc
