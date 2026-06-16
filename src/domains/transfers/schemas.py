"""Pydantic schemas for FPL transfer API responses."""

from datetime import datetime

from pydantic import BaseModel


class FPLTransferResponse(BaseModel):
    """Fields returned by GET /entry/{entry_id}/transfers/."""

    element_in: int
    element_in_cost: int
    element_out: int
    element_out_cost: int
    entry: int
    event: int
    time: datetime
