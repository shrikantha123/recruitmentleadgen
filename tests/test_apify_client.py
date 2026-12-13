from types import SimpleNamespace

from app.clients.apify_client import get_dataset_id, get_run_id


def test_get_run_metadata_from_sdk_object():
    run = SimpleNamespace(id="run-1", default_dataset_id="dataset-1")

    assert get_run_id(run) == "run-1"
    assert get_dataset_id(run) == "dataset-1"


def test_get_run_metadata_from_api_dictionary():
    run = {"id": "run-2", "defaultDatasetId": "dataset-2"}

    assert get_run_id(run) == "run-2"
    assert get_dataset_id(run) == "dataset-2"


def test_get_run_metadata_handles_missing_values():
    assert get_run_id({}) == "unknown"
    assert get_dataset_id({}) is None
