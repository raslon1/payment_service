from fastapi import APIRouter, Depends, HTTPException, status
from dishka.integrations.fastapi import FromDishka, inject

from src.application.services.payment_service import PaymentService
from src.domain.exceptions import UserNotFoundException, InvalidSignatureException
from src.presentation.schemas.payments import PaymentDto

router = APIRouter()


@router.post("/webhook")
@inject
async def process_payment_webhook(
    payment_data: PaymentDto, payment_service: FromDishka[PaymentService] = Depends()
):
    try:
        result = await payment_service.process_webhook_payment(payment_data)
        return result
    except InvalidSignatureException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except UserNotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )
