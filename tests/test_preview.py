"""Pruebas de la integración de vista previa con la plataforma C-A-B."""

import base64
import hashlib
import hmac
import json
import os
import time
import unittest
from unittest.mock import patch

import app as editor


def _token(key="previews/abc-123.pdf", api="https://app.example", secret="secreto-editor", exp=None):
    payload = {
        "key": key,
        "api": api,
        "exp": exp if exp is not None else int(time.time() * 1000) + 60_000,
    }
    codificado = base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b"=").decode()
    firma = base64.urlsafe_b64encode(
        hmac.new(secret.encode(), codificado.encode(), hashlib.sha256).digest()
    ).rstrip(b"=").decode()
    return f"{codificado}.{firma}"


class FakeResponse:
    def __init__(self, data: bytes, status=200, content_type="application/pdf"):
        self.data = data
        self.status = status
        self.headers = {"Content-Type": content_type}

    def read(self):
        return self.data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.client = editor.app.test_client()
        self.headers = {"X-Pliego": "1"}
        self.env = patch.dict(
            os.environ,
            {
                "BOLETINES_EDITOR_TOKEN_SECRET": "secreto-editor",
                "PLIEGO_PREVIEW_ONLY": "0",
            },
        )
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_guarda_y_valida_tokens(self):
        valido = _token()
        payload = editor._preview_token_valido(valido)
        self.assertEqual(payload["key"], "previews/abc-123.pdf")
        self.assertEqual(payload["api"], "https://app.example")
        self.assertIsNone(editor._preview_token_valido(valido + "x"))
        self.assertIsNone(editor._preview_token_valido(_token(exp=int(time.time() * 1000) - 1)))
        self.assertIsNone(editor._preview_token_valido(_token(key="documentos/x.pdf")))

    def test_sirve_el_pdf_desde_la_plataforma(self):
        token = _token()
        with patch.object(editor.urllib.request, "urlopen") as urlopen:
            urlopen.return_value.__enter__.return_value = FakeResponse(b"%PDF-1.4 prueba")
            res = self.client.get(
                f"/api/preview/pdf?token={token}",
                headers=self.headers,
            )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.mimetype, "application/pdf")
        self.assertEqual(res.data, b"%PDF-1.4 prueba")
        url = urlopen.call_args.args[0].full_url
        self.assertTrue(url.startswith("https://app.example/api/documentos/bulk/editor/preview?token="))

    def test_guarda_el_pdf_editado_en_la_plataforma(self):
        token = _token()
        with patch.object(editor, "_respuesta_plataforma", return_value=(200, b'{"ok": true}', "application/json")) as platform:
            res = self.client.post(
                f"/api/preview/save?token={token}",
                headers=self.headers,
                data=b"%PDF-1.4 editado",
                content_type="application/pdf",
            )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json(), {"ok": True})
        self.assertEqual(platform.call_args.args[0], "PUT")
        self.assertEqual(platform.call_args.kwargs["data"], b"%PDF-1.4 editado")

    def test_rechaza_tokens_ausentes_y_pdfs_invalidos(self):
        self.assertEqual(
            self.client.get("/api/preview/pdf", headers=self.headers).status_code, 401
        )
        token = _token()
        res = self.client.post(
            f"/api/preview/save?token={token}",
            headers=self.headers,
            data=b"no es un pdf",
            content_type="application/pdf",
        )
        self.assertEqual(res.status_code, 422)

    def test_modo_solo_preview_exige_token_en_las_apis(self):
        with patch.dict(os.environ, {"PLIEGO_PREVIEW_ONLY": "1"}):
            sin_token = self.client.post("/api/ping", headers=self.headers, json={"keys": []})
            self.assertEqual(sin_token.status_code, 403)
            token = _token()
            con_token = self.client.post(
                "/api/ping",
                headers={**self.headers, "X-Preview-Token": token},
                json={"keys": []},
            )
            self.assertEqual(con_token.status_code, 204)


if __name__ == "__main__":
    unittest.main()
