from __future__ import annotations

import sys
from pathlib import Path

import pytest

from kamidana.debug import gentleerror


def test_onefile_cli_passes_error_frame_limit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from kamidana.commands.onefile import main

    seen: dict[str, object] = {}

    def translate_error(exc: Exception, **kwargs: object) -> str:
        seen.update(kwargs)
        return "rendered error"

    monkeypatch.setattr(gentleerror, "translate_error", translate_error)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys, "argv", ["kamidana", "--error-frames", "2", "./missing.j2"]
    )

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 1
    assert seen["level"] == 2


def test_batch_cli_passes_error_frame_limit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from kamidana.commands.manyfiles import main

    seen: dict[str, object] = {}

    def translate_error(exc: Exception, **kwargs: object) -> str:
        seen.update(kwargs)
        return "rendered error"

    monkeypatch.setattr(gentleerror, "translate_error", translate_error)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "batch.yaml").write_text(
        "- template: ./missing.j2\n"
        "  dst: out.txt\n"
    )
    monkeypatch.setattr(
        sys, "argv", ["kamidana-batch", "--error-frames", "3", "batch.yaml"]
    )

    with pytest.raises(SystemExit) as exc_info:
        main()

    assert exc_info.value.code == 1
    assert seen["level"] == 3
