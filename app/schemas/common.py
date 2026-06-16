from typing import Any, Generic, List, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


DataT = TypeVar("DataT")


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        from_attributes=True,
        populate_by_name=True,
    )


class Result(BaseModel, Generic[DataT]):
    code: int = 1
    msg: str = "success"
    data: Optional[DataT] = None


class PageResult(CamelModel, Generic[DataT]):
    total: int
    records: List[DataT] = Field(default_factory=list)


def success(data: Any = None) -> Result[Any]:
    return Result(data=data)
