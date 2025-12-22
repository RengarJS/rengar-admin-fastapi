from typing import Any, Optional, TypeVar, Generic
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )

    code: str
    message: str
    data: Optional[T] = None


class ResponseUtil:
    success_code = "000000"
    success_message = "success"
    fail_code = "-1"
    unauth_code = "401"

    @staticmethod
    def success(data: Any = None):
        return ApiResponse(
            code=ResponseUtil.success_code,
            message=ResponseUtil.success_message,
            data=data,
        )

    @staticmethod
    def fail(message: str = "fail"):
        return ApiResponse(code=ResponseUtil.fail_code, message=message)

    @staticmethod
    def unauth(message: str = "unauthorized"):
        return ApiResponse(code=ResponseUtil.unauth_code, message=message)
