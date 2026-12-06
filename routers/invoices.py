import logging

from fastapi import APIRouter

from schemas import Customer

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/invoice")
async def getInvoice(c1: Customer):
    logger.info("Received POST /invoice")
    return c1
