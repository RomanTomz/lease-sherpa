"""Tests for CLI command wiring and argument handling."""

import os
import tempfile
from pathlib import Path
from types import SimpleNamespace

from click.testing import CliRunner

import lease_sherpa.cli as cli_module


class FakeOrchestrator:
    """Lightweight orchestrator stub for CLI tests."""

    async def analyze_document(self, file_path, doc_type):
        return SimpleNamespace(
            document=SimpleNamespace(summary=f"Processed {file_path} as {doc_type.value}"),
            key_insights=["Test insight"],
            potential_issues=[],
        )


def test_analyze_command_accepts_file_and_type(monkeypatch):
    """`analyze` should accept FILE_PATH and --type and run successfully."""
    
    monkeypatch.setattr(cli_module, "LeaseAdvisorOrchestrator", FakeOrchestrator)

    # Create a temp file for testing since click.Path(exists=True) requires it
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("Sample lease content")
        temp_file = f.name

    try:
        runner = CliRunner()
        result = runner.invoke(
            cli_module.cli,
            ["analyze", temp_file, "--type", "lease_agreement"],
        )

        assert result.exit_code == 0
        assert "Analysis Complete" in result.output
        assert "Processed" in result.output
        assert "lease_agreement" in result.output
    finally:
        os.unlink(temp_file)
