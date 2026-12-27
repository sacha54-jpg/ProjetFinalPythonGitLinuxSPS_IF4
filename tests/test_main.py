"""Test of the terminal summary, on the offline sample."""

from main import main


def test_summary_on_the_offline_sample(capsys):
    assert main(["--source", "sample"]) == 0

    output = capsys.readouterr().out
    assert "OFFLINE SAMPLE" in output
    assert "Airbnb (ABNB)" in output
    assert "Return (%)" in output
