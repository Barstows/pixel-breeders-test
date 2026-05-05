from pydantic import BaseModel, EmailStr, field_validator


class RegisterSchema(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str):
        # === PASSWORD LENGTH VALIDATION ===
        if len(value.encode("utf-8")) > 72:
            raise ValueError(
                "Password must be at most 72 bytes"
            )

        if len(value) < 8:
            raise ValueError(
                "Password must be at least 8 characters"
            )

        return value


class LoginSchema(BaseModel):
    email: EmailStr
    password: str