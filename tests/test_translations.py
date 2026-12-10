import json
from pathlib import Path


ROOT = Path(__file__).parents[1] / "custom_components/hybrid_airtag"


def test_translation_files_are_valid_json():
    for path in [ROOT / "strings.json", * (ROOT / "translations").glob("*.json")]:
        data = json.loads(path.read_text())
        assert "config" in data
        assert "step" in data["config"]
