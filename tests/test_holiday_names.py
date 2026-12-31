from click.testing import CliRunner

from retailcalendar import Cal454
from retailcalendar.cli import get_calendar


def _unwrapped(text):
    # Rich wraps long holiday names on narrow terminals.
    return " ".join(text.split())


def test_names_are_opt_in_and_follow_the_fiscal_year():
    runner = CliRunner()
    args = ["-s", "2", "-r", "US", "2025"]
    plain = runner.invoke(get_calendar, args)
    assert plain.exit_code == 0
    assert "Christmas Day" not in plain.output

    named = runner.invoke(get_calendar, ["--holiday_names", *args])
    assert named.exit_code == 0, named.output
    assert named.output.startswith(plain.output.rstrip())
    output = _unwrapped(named.output)
    assert "2025-01-01" not in output
    assert "2026-02-16" not in output
    assert output.index("2025-12-25 Christmas Day") < output.index(
        "2026-01-01 New Year's Day"
    )


def test_names_include_local_and_inherited_holidays_without_highlights():
    result = CliRunner().invoke(get_calendar, ["-d", "-n", "-r", "BR-SP-SAO", "2025"])
    assert result.exit_code == 0, result.output
    output = _unwrapped(result.output)
    assert "2025-01-25 Aniversário de São Paulo" in output
    assert "2025-07-09 Revolução Constitucionalista de 1932" in output
    assert "2025-12-25 Natal" in output
    assert "2026-01-01 Confraternização Universal" in output  # Week 53
    assert "Aniversário de Curitiba" not in output


def test_names_preserve_two_holidays_on_the_same_day(capsys):
    Cal454(2019).format_year(region="BR", show_holiday_names=True)
    output = _unwrapped(capsys.readouterr().out)
    assert "2019-04-21 Páscoa" in output
    assert "2019-04-21 Tiradentes" in output
