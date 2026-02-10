from tiki_fetcher.processing.transform import clean_description

def test_clean_description():
    assert clean_description('<\r>10--20%!!!') == '10-20%'