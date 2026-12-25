"""Prevent a mistyped device gate from installing/running a partial selection."""
from pathlib import Path
import pytest
from scripts.v13_test_android import selected_test_sources

BUILD = Path(__file__).resolve().parents[2] / "artifacts/v1.3/m3/build-0011"

def test_selection_is_bound_to_actual_frozen_build_inputs():
    selected = selected_test_sources(BUILD, "org.packrag.product.StrictManifestDeviceTest,org.packrag.product.StrictDatabaseDeviceTest")
    assert len(selected) == 2
    assert all(len(value["source_sha256"]) == 64 and "/src/androidTest/" in value["source"] for value in selected.values())

@pytest.mark.parametrize("selection", [
    "org.packrag.product.ManifestSchemaDeviceTest", "org.packrag.product.DatabaseValidationDeviceTest",
    "org.packrag.product.MainActivity", "", "org.packrag.product.StrictManifestDeviceTest,",
    "org.packrag.product.StrictManifestDeviceTest,org.packrag.product.StrictManifestDeviceTest",
    "org.packrag.product.StrictManifestDeviceTest#method",
])
def test_bad_device_gate_selection_rejected_before_adb(selection):
    with pytest.raises(AssertionError): selected_test_sources(BUILD, selection)
