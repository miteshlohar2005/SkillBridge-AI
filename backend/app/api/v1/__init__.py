from fastapi import APIRouter

from app.api.v1.admin import router as admin_router
from app.api.v1.auth import router as auth_router
from app.api.v1.college import router as college_router
from app.api.v1.company import router as company_router
from app.api.v1.cv import router as cv_router
from app.api.v1.health import router as health_router
from app.api.v1.jobs import router as jobs_router
from app.api.v1.market import router as market_router
from app.api.v1.organizations import router as organizations_router
from app.api.v1.resumes import router as resumes_router
from app.api.v1.students import router as students_router
from app.api.v1.users import router as users_router

router = APIRouter(prefix="/api/v1")
router.include_router(health_router, tags=["Health"])
router.include_router(auth_router)
router.include_router(users_router)
router.include_router(admin_router)
router.include_router(college_router)
router.include_router(company_router)
router.include_router(students_router)
router.include_router(jobs_router)
router.include_router(resumes_router)
router.include_router(market_router)
router.include_router(cv_router)
router.include_router(organizations_router)
