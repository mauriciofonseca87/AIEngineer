# routers/estimations.py
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from app.schemas.estimation import EstimationRequest, EstimationResponse
from app.services.llm_service import generate_estimation
from app.services.llm_service import generate_estimation_stream

router = APIRouter(prefix="/api/v1", tags=["estimations"])

@router.post("/estimate", response_model=EstimationResponse)
async def estimate(request: EstimationRequest):
    result = await generate_estimation(request.transcription)
    return result


@router.post("/estimate_stream")
async def estimate_stream(request: EstimationRequest):
    return StreamingResponse(
        generate_estimation_stream(request.transcription),
        media_type="text/plain",
    )