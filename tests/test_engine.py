from sentiment.engine import normalize_label


def test_normalize_hf_labels():
    assert normalize_label("LABEL_0") == "negative"
    assert normalize_label("LABEL_1") == "neutral"
    assert normalize_label("LABEL_2") == "positive"
    assert normalize_label("POS") == "positive"
    assert normalize_label("star 1") == "negative"
    assert normalize_label("5 stars") == "positive"
