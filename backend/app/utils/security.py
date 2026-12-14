import base64
import hashlib
import uuid
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import ACCESS_TOKEN_EXPIRE_MINUTES, ALGORITHM, get_jwt_secret

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
_PREHASH_PREFIX = "$sha256-bcrypt$"


def _prehash_password(password: str) -> str:
    """Pre-hash arbitrary-length UTF-8 passwords to a fixed 44-byte base64 SHA-256 digest."""
    digest = hashlib.sha256(password.encode("utf-8")).digest()
    return base64.b64encode(digest).decode("ascii")


def hash_password(password: str) -> str:
    """Hash a password securely without silent >72-byte truncation."""
    prehashed = _prehash_password(password)
    return f"{_PREHASH_PREFIX}{pwd_context.hash(prehashed)}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against current pre-hashed or legacy bcrypt hashes."""
    if not hashed_password:
        return False

    if hashed_password.startswith(_PREHASH_PREFIX):
        raw_hash = hashed_password[len(_PREHASH_PREFIX):]
        return pwd_context.verify(_prehash_password(plain_password), raw_hash)

    # Legacy hash compatibility for existing <=72-byte passwords; never silently truncate >72 bytes.
    if len(plain_password.encode("utf-8")) > 72:
        return False
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(
    user_id: int,
    role: str = "student",
    expires_delta: timedelta | None = None,
) -> str:
    """Create a signed JWT access token honoring ACCESS_TOKEN_EXPIRE_MINUTES."""
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))

    payload = {
        "sub": str(user_id),
        "role": role,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": expire,
        "jti": uuid.uuid4().hex,
    }

    return jwt.encode(payload, get_jwt_secret(), algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Decode and strictly validate required JWT claims and signature."""
    try:
        payload = jwt.decode(
            token,
            get_jwt_secret(),
            algorithms=[ALGORITHM],
            options={"require_sub": True, "require_exp": True},
        )
    except JWTError as exc:
        raise ValueError("Invalid or expired token") from exc

    if payload.get("type") != "access":
        raise ValueError("Invalid token type")

    return payload
