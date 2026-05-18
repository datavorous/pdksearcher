__all__ = ["PDKRetrieval"]


def __getattr__(name):
    if name == "PDKRetrieval":
        from .retrieval import PDKRetrieval

        return PDKRetrieval
    raise AttributeError(name)
