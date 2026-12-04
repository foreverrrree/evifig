def run_paper_pipeline(*args, **kwargs):
    from .pipeline import run_paper_pipeline as _run
    return _run(*args, **kwargs)

__all__ = ["run_paper_pipeline"]
