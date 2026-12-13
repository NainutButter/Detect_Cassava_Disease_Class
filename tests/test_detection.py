import base64
import os
import unittest
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd
from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image

from cassava.api import detection as detection_api
from cassava.api.detection import router as detection_router
from cassava.config import _positive_int_from_env
from cassava.error_handlers import internal_error_handler
from cassava.presentation.pages import router as presentation_router
from cassava.services.detection import InvalidImageError, run_detection


class FakeResults:
    def __init__(self, detections):
        self.ims = [np.zeros((2, 2, 3), dtype=np.uint8)]
        self._detections = detections

    def render(self):
        pass

    def pandas(self):
        return SimpleNamespace(xyxy=[self._detections])


def _make_image_bytes():
    image_buffer = BytesIO()
    Image.new("RGB", (2, 2)).save(image_buffer, format="PNG")
    return image_buffer.getvalue()


def _make_detection_app(model):
    app = FastAPI()
    app.add_exception_handler(Exception, internal_error_handler)
    app.include_router(detection_router)
    app.state.model_cassava = model
    return app


class DetectionServiceTests(unittest.TestCase):
    def test_presentation_routes_keep_existing_paths(self):
        routes = {route.path for route in presentation_router.routes}

        self.assertEqual(
            routes,
            {
                "/",
                "/Home",
                "/Healthy",
                "/CBSD",
                "/CGM",
                "/CMD",
                "/CBB",
                "/About",
                "/Detect",
            },
        )

    def test_presentation_endpoints_serve_html(self):
        app = FastAPI()
        app.include_router(presentation_router)

        with TestClient(app) as client:
            for path in (
                "/Home",
                "/Healthy",
                "/CBSD",
                "/CGM",
                "/CMD",
                "/CBB",
                "/About",
                "/Detect",
            ):
                with self.subTest(path=path):
                    response = client.get(path)
                    self.assertEqual(response.status_code, 200)
                    self.assertIn("text/html", response.headers["content-type"])
                    self.assertNotIn('href="/Contact"', response.text)
                    self.assertIn('href="/static/site.css"', response.text)
                    self.assertIn('class="site-header"', response.text)
                    self.assertNotIn('href="/static/image-credits.txt"', response.text)
                    self.assertIn('class="site-footer"', response.text)
                    if path == "/Home":
                        self.assertEqual(response.text.count('class="condition-card"'), 5)
                        self.assertIn('class="condition-grid"', response.text)
                        for disease_path in ("/Healthy", "/CBSD", "/CGM", "/CMD", "/CBB"):
                            self.assertIn(f'href="{disease_path}"', response.text)
                    if path == "/Detect":
                        self.assertNotIn("innerHTML", response.text)
                        self.assertIn("textContent", response.text)
                        self.assertIn('id="file-input"', response.text)
                        self.assertIn("async function uploadImage(event)", response.text)
                        self.assertIn("fetch('/detectImage'", response.text)
                        self.assertIn("No cassava leaf or disease class was detected.", response.text)
                    if path == "/About":
                        self.assertIn("AI-assisted insights for cassava leaves", response.text)
                        self.assertIn("aria-current=\"page\"", response.text)

    def test_contact_page_is_removed(self):
        app = FastAPI()
        app.include_router(presentation_router)

        with TestClient(app) as client:
            response = client.get("/Contact")

        self.assertEqual(response.status_code, 404)

    def test_disease_galleries_do_not_use_blocked_image_host(self):
        app = FastAPI()
        app.include_router(presentation_router)

        with TestClient(app) as client:
            for path in ("/Healthy", "/CBSD", "/CGM", "/CMD", "/CBB"):
                with self.subTest(path=path):
                    response = client.get(path)
                    self.assertEqual(response.status_code, 200)
                    self.assertNotIn("img5.pic.in.th", response.text)

    def test_upload_size_limit_returns_413(self):
        app = _make_detection_app(lambda image, size: self.fail("model should not run"))

        with patch.object(detection_api, "MAX_IMAGE_UPLOAD_BYTES", 4):
            with TestClient(app) as client:
                response = client.post(
                    "/detectImage",
                    files={"file": ("cassava.png", _make_image_bytes(), "image/png")},
                )

        self.assertEqual(response.status_code, 413)

    def test_invalid_image_returns_400_without_running_model(self):
        app = _make_detection_app(lambda image, size: self.fail("model should not run"))

        with TestClient(app) as client:
            response = client.post(
                "/detectImage",
                files={"file": ("invalid.png", b"not an image", "image/png")},
            )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Uploaded file is not a valid image")

    def test_image_pixel_limit_returns_400(self):
        app = _make_detection_app(lambda image, size: self.fail("model should not run"))

        with patch("cassava.services.detection.MAX_IMAGE_PIXELS", 3):
            with TestClient(app) as client:
                response = client.post(
                    "/detectImage",
                    files={"file": ("cassava.png", _make_image_bytes(), "image/png")},
                )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Image dimensions exceed the allowed limit")

    def test_run_detection_preserves_response_shape_and_disease_details(self):
        results = FakeResults(pd.DataFrame([{"name": "Healthy", "confidence": 0.9}]))
        calls = []

        def model(image, size):
            calls.append((image, size))
            return results

        response = run_detection(_make_image_bytes(), model)

        self.assertEqual(set(response), {"image", "labels"})
        self.assertEqual(
            response["labels"],
            [["Healthy", "ใบมันสำปะหลังที่แข็งแรง", "ไม่มีการดูแลรักษาที่จำเป็น", 0.9]],
        )
        self.assertTrue(response["image"].startswith("data:image/jpeg;base64,"))
        decoded_image = base64.b64decode(response["image"].split(",", 1)[1])
        self.assertEqual(Image.open(BytesIO(decoded_image)).format, "JPEG")
        self.assertEqual(calls[0][1], 640)

    def test_run_detection_uses_unknown_disease_fallback(self):
        results = FakeResults(pd.DataFrame([{"name": "Unknown", "confidence": 0.7}]))

        response = run_detection(_make_image_bytes(), lambda image, size: results)

        self.assertEqual(
            response["labels"],
            [["Unknown", "ไม่สามารถตรวจจับได้", "โปรดอัพโหลดรูปใหม่", 0.7]],
        )

    def test_detect_image_endpoint_keeps_existing_response_contract(self):
        app = _make_detection_app(lambda image, size: FakeResults(
            pd.DataFrame([{"name": "Healthy", "confidence": 0.9}])
        ))

        with TestClient(app) as client:
            response = client.post(
                "/detectImage",
                files={"file": ("cassava.png", _make_image_bytes(), "image/png")},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()), {"image", "labels"})
        self.assertEqual(response.json()["labels"][0][0], "Healthy")

    def test_unhandled_errors_are_logged_without_leaking_details(self):
        app = FastAPI()
        app.add_exception_handler(Exception, internal_error_handler)

        @app.get("/failure")
        def fail():
            raise RuntimeError("private internal details")

        with self.assertLogs("cassava.error_handlers", level="ERROR") as captured:
            with TestClient(app, raise_server_exceptions=False) as client:
                response = client.get("/failure")

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {"detail": "Internal server error"})
        self.assertNotIn("private internal details", response.text)
        self.assertIn("Unhandled exception", captured.output[0])

    def test_environment_limits_must_be_positive_integers(self):
        with patch.dict(os.environ, {"IMAGE_LIMIT_FOR_TEST": "2048"}):
            self.assertEqual(_positive_int_from_env("IMAGE_LIMIT_FOR_TEST", 1024), 2048)
        with patch.dict(os.environ, {"IMAGE_LIMIT_FOR_TEST": "0"}):
            with self.assertRaisesRegex(ValueError, "must be a positive integer"):
                _positive_int_from_env("IMAGE_LIMIT_FOR_TEST", 1024)
        with patch.dict(os.environ, {"IMAGE_LIMIT_FOR_TEST": "invalid"}):
            with self.assertRaisesRegex(ValueError, "must be a positive integer"):
                _positive_int_from_env("IMAGE_LIMIT_FOR_TEST", 1024)

    def test_detection_service_rejects_non_image_payload(self):
        with self.assertRaises(InvalidImageError):
            run_detection(b"not an image", lambda image, size: self.fail("model should not run"))


if __name__ == "__main__":
    unittest.main()
