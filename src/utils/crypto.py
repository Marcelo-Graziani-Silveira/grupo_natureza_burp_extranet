import secrets
from hashlib import sha256
from base64 import urlsafe_b64encode
from typing import Tuple

def generate_pkce() -> Tuple[str, str]:
    """
    Gera code_verifier e code_challenge para PKCE

    Returns:
        Tuple[str, str]: (code_verifier, code_challenge)
    """
    code_verifier = secrets.token_urlsafe(32)
    code_challenge = urlsafe_b64encode(
        sha256(code_verifier.encode()).digest()
    ).rstrip(b'=').decode()
    return code_verifier, code_challenge
