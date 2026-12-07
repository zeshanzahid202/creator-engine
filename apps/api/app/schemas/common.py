from typing import Generic, TypeVar, Optional, List, Any
from pydantic import BaseModel, Field

DataT = TypeVar("DataT")

class PaginationMeta(BaseModel):
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=20, ge=1, le=100)
    total: int = Field(default=0, ge=0)
    pages: int = Field(default=1, ge=0)

class APIResponse(BaseModel, Generic[DataT]):
    success: bool = True
    data: Optional[DataT] = None
    message: Optional[str] = None
    meta: Optional[PaginationMeta] = None

class ErrorDetail(BaseModel):
    code: str
    message: str
    field: Optional[str] = None

class APIErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail
