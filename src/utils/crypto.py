import secrets
from hashlib import sha256
from base64 import urlsafe_b64encode
from typing import Tuple

def generate_pkce() -> Tuple[str, str]:
    """
    Gera um par code_verifier e code_challenge para fluxo PKCE (OAuth2).

    Implementa o padrão RFC 7636 para proteção contra ataques de interceptação
    de códigos de autorização no fluxo OAuth.

    O code_verifier é uma string aleatória criptograficamente segura (43-128 caracteres).
    O code_challenge é o hash SHA-256 do verifier, codificado em base64url sem padding.

    Retorna:
        Tuple[str, str]: Tupla contendo:
            - code_verifier: String aleatória para verificação
            - code_challenge: Versão transformada enviada ao servidor de autorização

    Exemplo:
        >>> verifier, challenge = generate_pkce()
        >>> len(verifier)  # 43 caracteres
        43
        >>> isinstance(challenge, str)
        True
    """
    # Gera string aleatória segura para uso criptográfico
    code_verifier = secrets.token_urlsafe(32)

    # Cria o challenge: hash SHA-256 + codificação base64url sem padding
    code_challenge = urlsafe_b64encode(
        sha256(code_verifier.encode()).digest()
    ).rstrip(b'=').decode()

    return code_verifier, code_challenge
