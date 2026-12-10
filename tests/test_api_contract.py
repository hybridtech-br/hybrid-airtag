from pathlib import Path


def test_findmy_adapter_uses_supported_async_api():
    api_file = Path(__file__).parents[1] / "custom_components/hybrid_airtag/api.py"
    source = api_file.read_text()
    assert "AsyncAppleAccount.from_json" in source
    assert "FindMyAccessory.from_json" in source
    assert "fetch_location(accessory)" in source
    assert "async_close" in source
