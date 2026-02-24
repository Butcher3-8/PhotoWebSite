from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

client = TestClient(app)


def make_jpeg_bytes() -> bytes:
    image = Image.new("RGB", (8, 8), color="red")
    output = BytesIO()
    image.save(output, format="JPEG")
    return output.getvalue()


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_jpg_to_img_success() -> None:
    files = {"file": ("sample.jpg", make_jpeg_bytes(), "image/jpeg")}
    response = client.post("/api/convert/jpg-to-img", files=files)
    assert response.status_code == 200
    assert "attachment; filename=\"sample.img\"" == response.headers["content-disposition"]
    assert len(response.content) > 0


def test_jpg_to_img_rejects_wrong_extension() -> None:
    files = {"file": ("sample.png", b"not-a-jpg", "image/png")}
    response = client.post("/api/convert/jpg-to-img", files=files)
    assert response.status_code == 400


def test_heic_to_png_rejects_invalid_data() -> None:
    files = {"file": ("photo.heic", b"invalid-data", "image/heic")}
    response = client.post("/api/convert/heic-to-png", files=files)
    assert response.status_code == 400
