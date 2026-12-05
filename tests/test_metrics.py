from pdasr.metrics.error_rates import wer, cer, normalize_text


def test_persian_normalization():
    assert normalize_text("كتاب يكي") == "کتاب یکی"


def test_error_rates_exact_match():
    assert wer("سلام دنیا", "سلام دنیا") == 0
    assert cer("سلام دنیا", "سلام دنیا") == 0
