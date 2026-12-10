from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_findmy_adapter_uses_supported_async_api():
    api_source = (ROOT / "custom_components/hybrid_airtag/api.py").read_text()
    coordinator_source = (
        ROOT / "custom_components/hybrid_airtag/coordinator.py"
    ).read_text()
    assert "AsyncAppleAccount.from_json" in api_source
    assert "FindMyAccessory.from_json" in api_source
    assert "await self._account.fetch_location(accessories)" in coordinator_source
    assert "await self._account.close()" in coordinator_source
