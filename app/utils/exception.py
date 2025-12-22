from fastapi import Request, FastAPI, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from .response import ResponseUtil


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """处理所有 HTTP 异常（包括 FastAPI 和 Starlette 抛出的）"""
    return JSONResponse(
        status_code=exc.status_code,
        content=(
            ResponseUtil.fail(message=exc.detail)
            if exc.status_code != status.HTTP_401_UNAUTHORIZED
            else ResponseUtil.unauth()
        ).model_dump(by_alias=True),
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content=ResponseUtil.fail(message="请求参数验证失败").model_dump(by_alias=True),
    )


async def general_exception_handler(request: Request, exc: Exception):
    """兜底：处理未捕获的异常"""

    print(exc)
    # TODO: 记录日志（生产环境）
    return JSONResponse(
        status_code=500,
        content=ResponseUtil.fail(message="内部服务器错误").model_dump(by_alias=True),
    )


# app/exceptions/__init__.py


def register_exception_handlers(app: FastAPI):
    """将所有异常处理器注册到 FastAPI 应用"""
    app.exception_handler(StarletteHTTPException)(http_exception_handler)
    app.exception_handler(RequestValidationError)(validation_exception_handler)
    app.exception_handler(Exception)(general_exception_handler)
