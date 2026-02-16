"""Tests for CLI command wiring and argument handling."""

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

    runner = CliRunner()
    result = runner.invoke(
        cli_module.cli,
        ["analyze", "data/sample_leases/sample_lease_agreement.txt", "--type", "lease_agreement"],
    )

    assert result.exit_code == 0
    assert "Analysis Complete" in result.output
    assert "Processed data/sample_leases/sample_lease_agreement.txt as lease_agreement" in result.output
