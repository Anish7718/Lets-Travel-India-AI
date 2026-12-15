from pydantic import BaseModel, EmailStr, Field, ConfigDict


# User Registration Schema
class UserRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


# User Login Schema
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Token Response Schema
class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# Refresh Token Request Schema
class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(min_length=32, max_length=255)


# User Response Schema
class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    is_active: bool
    is_email_verified: bool

    model_config = ConfigDict(from_attributes=True)


# Logout Response Schema
class LogoutResponse(BaseModel):
    message: str