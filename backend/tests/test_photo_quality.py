import io
import sqlite3

import cv2
import numpy as np
import pytest

from init_local import seed_catalog
from services.photo_quality import inspect_photo


def upload(value):
    image = np.full((256, 256, 3), value, np.uint8)
    return io.BytesIO(cv2.imencode(".png", image)[1].tobytes()), "side.png"


@pytest.mark.parametrize("level, warning", [(0, "偏暗"), (255, "过亮"), (128, "纹理较弱")])
def test_center_exposure(level, warning):
    result = inspect_photo(np.full((256, 256, 3), level, np.uint8))
    assert result["brightness"] == level
    assert any(warning in msg for msg in result["issues"])


def test_short_side():
    assert "分辨率" in inspect_photo(np.zeros((1, 512, 3), np.uint8))["issues"][0]


def test_duplicate_before_inference(client, monkeypatch):
    from services import authenticity_service
    monkeypatch.setattr(authenticity_service, "run_model", lambda *args: pytest.fail())
    res = client.post("/api/authenticity/check", data={"image1": upload(90), "image2": upload(90)})
    assert res.status_code == 400
    assert res.json["quality"]["duplicate"] is True


def test_quality_without_weights(client, monkeypatch):
    from services import authenticity_service
    monkeypatch.setattr(authenticity_service, "run_model", lambda *args: None)
    res = client.post("/api/authenticity/check", data={"image1": upload(10), "image2": upload(240)})
    assert res.status_code == 200
    assert res.json["score"] is None
    assert res.json["quality"]["back"]["brightness"] == 240


def test_empty_upload(client):
    data = {"image1": (io.BytesIO(), "empty.png"), "image2": upload(90)}
    assert client.post("/api/authenticity/check", data=data).status_code == 400


def test_catalog_dedup_and_preservation():
    csv = "pcgs_id,coin_name,kind,score,year,source\n1,A,XF,45,1914,x\n1,B,,,1914,y\n2,,,,,z\n"
    with sqlite3.connect(":memory:") as db:
        assert seed_catalog(db, io.StringIO(csv)) == dict(indexed=1, missing=1, duplicates=1)
        assert seed_catalog(db, io.StringIO(csv)) is None
        assert "A 1914 XF45" in db.execute("SELECT text FROM item").fetchone()[0]
