from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status as http_status

from app.api.deps import get_current_employee
from app.models.employee import Employee
from app.schemas.common import Result, success
from app.services import s3_service

router = APIRouter()


@router.post("", response_model=Result[str])
async def upload_image(
    file: UploadFile = File(...),
    _: Employee = Depends(get_current_employee),
):
    """Upload a dish image to S3 and return the public URL."""
    try:
        _, url = await s3_service.upload_image(file)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=http_status.HTTP_502_BAD_GATEWAY, detail=str(exc))
    return success(url)
