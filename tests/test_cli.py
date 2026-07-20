from __future__ import annotations

from click.testing import CliRunner

from limare_theme_engine.cli import main


def test_cli_validate_success(valid_edition):
    runner = CliRunner()
    result = runner.invoke(main, ["validate", str(valid_edition)])
    assert result.exit_code == 0
    assert "OK" in result.output


def test_cli_validate_failure(tmp_path):
    runner = CliRunner()
    result = runner.invoke(main, ["validate", str(tmp_path / "missing")])
    assert result.exit_code == 1


def test_cli_build_success(valid_edition, tmp_path):
    runner = CliRunner()
    output_dir = tmp_path / "output"
    result = runner.invoke(main, ["build", str(valid_edition), "-o", str(output_dir)])
    assert result.exit_code == 0, result.output
    assert list(output_dir.glob("*.zip"))


def test_cli_build_failure(tmp_path):
    runner = CliRunner()
    empty = tmp_path / "empty"
    empty.mkdir()
    result = runner.invoke(main, ["build", str(empty)])
    assert result.exit_code == 1


def test_cli_init_scaffolds_zero_config_edition(tmp_path):
    # v2: init only creates config.json + assets/ -- manifest.json and
    # palette.json are optional, not scaffolded by default.
    runner = CliRunner()
    dest = tmp_path / "new-edition"
    result = runner.invoke(main, ["init", "My New Theme", "-d", str(dest)])
    assert result.exit_code == 0, result.output
    assert (dest / "config.json").is_file()
    assert (dest / "assets").is_dir()
    assert not (dest / "manifest.json").exists()
    assert not (dest / "palette.json").exists()
    assert "home_background.png" in result.output


def test_cli_init_refuses_nonempty_dir(tmp_path):
    dest = tmp_path / "existing"
    dest.mkdir()
    (dest / "already-here.txt").write_text("hi")

    runner = CliRunner()
    result = runner.invoke(main, ["init", "Theme", "-d", str(dest)])
    assert result.exit_code == 1


def test_cli_scan_reports_auto_detected_roles(zero_config_edition):
    runner = CliRunner()
    result = runner.invoke(main, ["scan", str(zero_config_edition)])
    assert result.exit_code == 0, result.output
    assert "auto-detected from assets/" in result.output
    assert "home_background" in result.output
    assert "assets/home_background.png" in result.output


def test_cli_scan_reports_explicit_manifest(valid_edition):
    runner = CliRunner()
    result = runner.invoke(main, ["scan", str(valid_edition)])
    assert result.exit_code == 0, result.output
    assert "explicit manifest.json" in result.output


def test_cli_scan_failure_exit_code(tmp_path):
    runner = CliRunner()
    empty = tmp_path / "empty"
    empty.mkdir()
    result = runner.invoke(main, ["scan", str(empty)])
    assert result.exit_code == 1
