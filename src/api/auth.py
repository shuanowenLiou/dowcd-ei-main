from fastapi import APIRouter, Depends
from src.api.schemas.auth import (
    LoginRequest, LoginResponse,
    RegisterRequest, RegisterResponse,
    RefreshRequest, RefreshResponse,
    LogoutRequest, UserResponse
)
from src.application.dependencies import (
    get_current_user_id,
    get_user_service,
    get_token_service,
)
from src.domain.auth.services import UserService, TokenService

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/login", response_model=LoginResponse)
async def login(
    credentials: LoginRequest,
    token_service: TokenService = Depends(get_token_service)
):
    token_pair = token_service.authenticate(
        credentials.account,
        credentials.password
    )
    return LoginResponse(
        access_token=token_pair.access_token,
        refresh_token=token_pair.refresh_token
    )


@router.post("/register", response_model=RegisterResponse, status_code=201)
async def register(
    user_data: RegisterRequest,
    user_service: UserService = Depends(get_user_service)
):
    try:
        user = user_service.register(
            user_data.account,
            user_data.password,
            user_data.hospital_id,
            user_data.role_id
        )
        return RegisterResponse(
            id=user.id,
            account=user.account,
            hospital_id=user.hospital_id
        )
    except ValueError as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail=str(e))


@router.post("/refresh", response_model=RefreshResponse)
async def refresh_token(
    refresh_data: RefreshRequest,
    token_service: TokenService = Depends(get_token_service)
):
    token_pair = token_service.refresh(refresh_data.refresh_token)
    return RefreshResponse(
        access_token=token_pair.access_token,
        refresh_token=token_pair.refresh_token
    )


@router.post("/logout", status_code=204)
async def logout(
    logout_data: LogoutRequest,
    token_service: TokenService = Depends(get_token_service)
):
    token_service.revoke(logout_data.refresh_token)
    return None


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    user_id: int = Depends(get_current_user_id),
    user_service: UserService = Depends(get_user_service)
):
    user_with_roles = user_service.get_with_roles(user_id)
    return UserResponse(**user_with_roles.to_dict())