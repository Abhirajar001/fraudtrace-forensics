import pytest

from fraudtrace.recon import ReconError, normalize_target


def test_normalize_domain_and_ip():
    assert normalize_target(" Example.COM. ") == ("example.com", "domain")
    assert normalize_target("203.0.113.10") == ("203.0.113.10", "ip")


@pytest.mark.parametrize("target", ["https://example.com", "example", "not a domain", ""])
def test_rejects_urls_and_invalid_targets(target):
    with pytest.raises(ReconError):
        normalize_target(target)
