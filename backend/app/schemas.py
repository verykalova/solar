import re
from pydantic import BaseModel, ConfigDict, Field, field_validator

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Credentials(BaseModel):
    model_config = ConfigDict(extra="ignore")
    email: str = Field(strict=True, max_length=254)
    password: str = Field(strict=True, max_length=128)


class RegisterIn(Credentials):
    @field_validator("email")
    @classmethod
    def email(cls, v: str) -> str:
        v = v.strip().lower()
        if not EMAIL_RE.match(v):
            raise ValueError("Enter a valid email address")
        return v

    @field_validator("password")
    @classmethod
    def password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class SiteIn(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)
    clientName: str = Field(strict=True, min_length=1, max_length=200)
    address: str = Field(strict=True, min_length=1, max_length=300)
    latitude: float = Field(strict=True, ge=-90, le=90, allow_inf_nan=False)
    longitude: float = Field(strict=True, ge=-180, le=180, allow_inf_nan=False)
    roofAreaM2: float | None = Field(default=None, strict=True, gt=0, le=1_000_000, allow_inf_nan=False)
    peakKwp: float = Field(strict=True, gt=0, le=10_000, allow_inf_nan=False)

