"""Erros de domínio. Os services lançam; o handler global converte para HTTP.

O formato da resposta é `{"error": {"code": "snake_case", "message": "PT-BR"}}`.
"""


class DomainError(Exception):
    status_code = 400
    code = "erro_de_dominio"
    message = "Não foi possível completar a ação."

    def __init__(self, message: str | None = None, *, code: str | None = None) -> None:
        if message:
            self.message = message
        if code:
            self.code = code
        super().__init__(self.message)


class NotFound(DomainError):
    status_code = 404
    code = "nao_encontrado"
    message = "Não encontramos o que você procura."


class NotAuthenticated(DomainError):
    status_code = 401
    code = "nao_autenticado"
    message = "Faça login para continuar."


class PermissionDenied(DomainError):
    status_code = 403
    code = "sem_permissao"
    message = "Você não tem acesso a isso."


class Conflict(DomainError):
    status_code = 409
    code = "conflito"
    message = "Esse registro já existe."


class ValidationError(DomainError):
    status_code = 422
    code = "dados_invalidos"
    message = "Confira os dados enviados."


class RateLimited(DomainError):
    status_code = 429
    code = "muitas_tentativas"
    message = "Muitas tentativas. Espere um pouco e tente de novo."


class PaymentRequired(DomainError):
    status_code = 402
    code = "pagamento_necessario"
    message = "Esse recurso faz parte do Órbita Plus."


class ServiceUnavailable(DomainError):
    status_code = 503
    code = "servico_indisponivel"
    message = "Esse recurso está indisponível agora. Tente de novo em instantes."
