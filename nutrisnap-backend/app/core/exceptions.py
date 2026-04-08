"""
NutriSnap Custom Exceptions & Global Error Handlers
=====================================================
Centralized HTTP exception classes and FastAPI exception handlers
for consistent, structured error responses across the entire API.
"""

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError


# =============================================================================
#  Custom Exception Classes
# =============================================================================

class NutriSnapException(Exception):
    """Base exception for all NutriSnap application errors."""

    def __init__(
        self,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail: str = "An unexpected error occurred.",
        error_code: str = "INTERNAL_ERROR",
    ):
        self.status_code = status_code
        self.detail = detail
        self.error_code = error_code
        super().__init__(self.detail)


class AuthenticationError(NutriSnapException):
    """Raised when authentication fails (bad credentials, expired token)."""

    def __init__(self, detail: str = "Could not validate credentials."):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            error_code="AUTHENTICATION_FAILED",
        )


class AuthorizationError(NutriSnapException):
    """Raised when user lacks permission for a resource."""

    def __init__(self, detail: str = "You do not have permission to perform this action."):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            error_code="FORBIDDEN",
        )


class DuplicateResourceError(NutriSnapException):
    """Raised when attempting to create a resource that already exists."""

    def __init__(self, resource: str = "Resource"):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"{resource} already exists.",
            error_code="DUPLICATE_RESOURCE",
        )


class ResourceNotFoundError(NutriSnapException):
    """Raised when a requested resource is not found."""

    def __init__(self, resource: str = "Resource"):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} not found.",
            error_code="NOT_FOUND",
        )


class PasswordValidationError(NutriSnapException):
    """Raised when a password does not meet the security policy."""

    def __init__(self, violations: list[str]):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=" | ".join(violations),
            error_code="WEAK_PASSWORD",
        )


class TokenRevokedError(NutriSnapException):
    """Raised when a revoked refresh token is used."""

    def __init__(self):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked. Please log in again.",
            error_code="TOKEN_REVOKED",
        )


class SubscriptionError(NutriSnapException):
    """Raised for subscription-related business rule violations."""

    def __init__(self, detail: str = "Subscription error."):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
            error_code="SUBSCRIPTION_ERROR",
        )


class PaymentGatewayError(NutriSnapException):
    """Raised when the payment gateway (Razorpay) returns an error."""

    def __init__(self, detail: str = "Payment gateway error. Please try again later."):
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=detail,
            error_code="PAYMENT_GATEWAY_ERROR",
        )


# =============================================================================
#  Global Exception Handlers
# =============================================================================

def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers on the FastAPI application."""

    @app.exception_handler(NutriSnapException)
    async def nutrisnap_exception_handler(
        request: Request, exc: NutriSnapException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": {
                    "code": exc.error_code,
                    "message": exc.detail,
                },
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = []
        for error in exc.errors():
            field = " -> ".join(str(loc) for loc in error["loc"])
            errors.append({"field": field, "message": error["msg"]})

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Request validation failed.",
                    "details": errors,
                },
            },
        )
