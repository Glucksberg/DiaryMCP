from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from shared.utils import load_yaml

DEFAULT_PATTERNS = {
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b": "[EMAIL]",
    r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b": "[IP]",
    r"(password|pwd|passwd|pass)=[^;\s]+": r"\1=[REDACTED]",
    r"sk-[a-zA-Z0-9]{20,}": "[OPENAI_KEY]",
    r"(?:api|secret|token)_key\s*[:=]\s*['\"]?[a-zA-Z0-9_-]{16,}": "[API_KEY]",
}


class DataAnonymizer:
    """Apply anonymisation rules prior to uploading context."""

    def __init__(
        self,
        manifest_path: str | Path,
        private_rules_path: Optional[str | Path] = None,
    ) -> None:
        self.manifest_path = Path(manifest_path)
        self.private_rules_path = (
            Path(private_rules_path)
            if private_rules_path
            else self.manifest_path.parent.parent / ".diaryprivate"
        )
        self.config = self._load_manifest()
        self.custom_patterns = self._load_private_rules()
        self.compiled_patterns = self._compile_patterns()

    def anonymize(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return self._recursive_anonymize(data)

    # ------------------------------------------------------------------

    def _load_manifest(self) -> Dict[str, Any]:
        if self.manifest_path.exists():
            try:
                return load_yaml(self.manifest_path)
            except Exception:  # pragma: no cover - invalid yaml fallback
                return {}
        return {}

    def _load_private_rules(self) -> List[str]:
        path = self.private_rules_path
        if path and path.exists():
            return [line.strip() for line in path.read_text().splitlines() if line.strip()]
        return []

    def _compile_patterns(self) -> List[tuple[re.Pattern[str], str]]:
        patterns: Dict[str, str] = {}
        patterns.update(DEFAULT_PATTERNS)
        for raw in self.custom_patterns:
            if raw.startswith("regex::"):
                _, pattern, replacement = raw.split("::", 2)
                patterns[pattern] = replacement
            else:  # treat as literal string
                patterns[re.escape(raw)] = "[REDACTED]"

        # Config-specified patterns
        for entry in self.config.get("privacy", {}).get("custom_rules", []):
            pattern = entry.get("pattern")
            replacement = entry.get("replacement", "[REDACTED]")
            if pattern:
                patterns[pattern] = replacement

        compiled = []
        for pattern, replacement in patterns.items():
            compiled.append((re.compile(pattern, flags=re.IGNORECASE), replacement))
        return compiled

    def _recursive_anonymize(self, value: Any) -> Any:
        if isinstance(value, dict):
            return {key: self._recursive_anonymize(val) for key, val in value.items()}
        if isinstance(value, list):
            return [self._recursive_anonymize(item) for item in value]
        if isinstance(value, str):
            return self._anonymize_string(value)
        return value

    def _anonymize_string(self, text: str) -> str:
        anonymized = text
        for pattern, replacement in self.compiled_patterns:
            anonymized = pattern.sub(replacement, anonymized)
        return anonymized

    # Utility methods ---------------------------------------------------

    @staticmethod
    def hash_identifier(value: str) -> str:
        return hashlib.sha256(value.encode("utf-8")).hexdigest()[:8]
