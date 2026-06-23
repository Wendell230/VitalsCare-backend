"""
Exceções específicas do domínio de usuários.

Por que exceções próprias e não só strings?
Porque o exception_handler do DRF mapeia o TIPO da exceção para um HTTP status code.
EmailJaCadastradoException → 409 Conflict
CredenciaisInvalidasException → 401 Unauthorized
"""


class EmailJaCadastradoException(Exception):
    """Disparada quando se tenta registrar um e-mail que já existe."""


class CredenciaisInvalidasException(Exception):
    """Disparada quando e-mail/senha não conferem."""
