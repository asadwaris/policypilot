from typer.testing import CliRunner

from policypilot.cli import app

runner = CliRunner()


def test_cli_lists_commands():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    for command in ("download", "parse", "show"):
        assert command in result.output
