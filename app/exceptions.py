class NIRError(Exception):
    pass


class ConfigurationError(NIRError):
    pass


class LLMError(NIRError):
    pass


class RAGError(NIRError):
    pass


class DocumentLoadError(RAGError):
    pass


class EmbeddingError(RAGError):
    pass


class VectorStoreError(RAGError):
    pass


class AgentError(NIRError):
    pass


class GenerationError(NIRError):
    pass


class ValidationError(NIRError):
    pass


class ExportError(NIRError):
    pass
