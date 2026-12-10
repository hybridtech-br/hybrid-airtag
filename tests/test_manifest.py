import json
from pathlib import Path


def test_manifest_has_required_metadata():
    manifest = json.loads(
        (
            Path(__file__).parents[1]
            / "custom_components/hybrid_airtag/manifest.json"
        ).read_text()
    )
    assert manifest["domain"] == "hybrid_airtag"
    assert manifest["config_flow"] is True
    assert manifest["version"] == "0.2.0"
