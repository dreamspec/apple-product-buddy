from app.utils.domain_guard import AppleIndiaDomainGuard


def test_allows_apple_india_buy_page() -> None:
    guard = AppleIndiaDomainGuard("https://www.apple.com/in/")
    assert guard.is_allowed("https://www.apple.com/in/shop/buy-mac/macbook-air")


def test_rejects_non_india_region() -> None:
    guard = AppleIndiaDomainGuard("https://www.apple.com/in/")
    assert not guard.is_allowed("https://www.apple.com/us/macbook-air/")


def test_rejects_non_www_host() -> None:
    guard = AppleIndiaDomainGuard("https://www.apple.com/in/")
    assert not guard.is_allowed("https://support.apple.com/en-in")


def test_normalizes_relative_path() -> None:
    guard = AppleIndiaDomainGuard("https://www.apple.com/in/")
    assert guard.ensure_allowed("/in/shop/buy-mac/mac-studio") == "https://www.apple.com/in/shop/buy-mac/mac-studio"

