from typing import Any


class ResourceNotFoundError(Exception):
    def __init__(self, resource: str, identifier: Any):
        self.resource = resource
        self.identifier = identifier
        super().__init__(f"{resource} com identificador {identifier} não encontrado.")


class BusinessRuleViolationError(Exception):
    """Erro gerado quando uma operação viola uma regra de negócio."""
