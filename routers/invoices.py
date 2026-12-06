from fastapi import APIRouter

from schemas import Customer

router = APIRouter()


@router.post("/invoice")
async def getInvoice(c1: Customer):
    return c1
