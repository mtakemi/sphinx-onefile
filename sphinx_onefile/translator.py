"""HTML translator for the onefile builder.

When Sphinx's HTML writer looks up section numbers (toctree :numbered:), figure
numbers (numfig) and equation numbers, it uses the single-page keys
(``<docname>/#<id>`` etc.) only when ``builder.name == "singlehtml"``.
onefile is based on singlehtml but has a different name, so the numbers would
not be found. While a number is being looked up, the builder is made to look
like "singlehtml" so that Sphinx's own logic is used.
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

from docutils import nodes
from sphinx.writers.html5 import HTML5Translator


class _SingleHTMLName:
    """Returns "singlehtml" for name and delegates everything else to the real builder."""

    name = "singlehtml"

    def __init__(self, builder: Any) -> None:
        object.__setattr__(self, "_builder", builder)

    def __getattr__(self, attr: str) -> Any:
        return getattr(self._builder, attr)

    def __setattr__(self, attr: str, value: Any) -> None:
        setattr(self._builder, attr, value)


class OneFileTranslator(HTML5Translator):
    @contextmanager
    def _as_singlehtml(self) -> Iterator[None]:
        builder = self.builder
        self.builder = _SingleHTMLName(builder)  # type: ignore[assignment]
        try:
            yield
        finally:
            self.builder = builder

    def get_secnumber(self, node: nodes.Element) -> tuple[int, ...] | None:
        with self._as_singlehtml():
            return super().get_secnumber(node)

    def add_fignumber(self, node: nodes.Element) -> None:
        with self._as_singlehtml():
            super().add_fignumber(node)

    def visit_math_block(self, node: nodes.math_block, math_env: str = "") -> None:
        with self._as_singlehtml():
            super().visit_math_block(node, math_env)
