"""Markdown prompt loading with variable injection."""
from __future__ import annotations

from pathlib import Path


class PromptLoader:
    """Loads prompt templates from markdown files and injects placeholders."""

    def __init__(self, prompt_dir: Path | None = None) -> None:
        self._prompt_dir = prompt_dir or Path(__file__).resolve().parents[2] / "prompts"

    def load(self, name: str, variables: dict[str, object] | None = None) -> str:
        safe_name = name if name.endswith(".md") else f"{name}.md"
        path = (self._prompt_dir / safe_name).resolve()
        if self._prompt_dir.resolve() not in path.parents and path != self._prompt_dir.resolve():
            raise ValueError("Prompt path escapes the prompt directory.")
        if not path.exists():
            raise FileNotFoundError(f"Prompt '{safe_name}' was not found.")
        template = path.read_text(encoding="utf-8")
        return self.render(template, variables or {})

    def render(self, template: str, variables: dict[str, object]) -> str:
        rendered = template
        for key, value in variables.items():
            rendered = rendered.replace("{{" + key + "}}", str(value))
        return rendered
