from fastapi import APIRouter

from .api import router as api_router
from .auth import router as auth_router
from .captcha import router as captcha_router
from .menu import router as menu_router
from .role import router as role_router
from .user import router as user_router

router = APIRouter()

router.include_router(auth_router)
router.include_router(user_router)
router.include_router(role_router)
router.include_router(menu_router)
router.include_router(api_router)
router.include_router(captcha_router)
