"""Pruebas de la integración de vista previa y documentos finales con la plataforma C-A-B."""

import base64
import hashlib
import hmac
import json
import os
import time
import unittest
from unittest.mock import patch

import app as editor


def _token(
    key="previews/abc-123.pdf",
    get_url="https://r2.example/get",
    put_url="https://r2.example/put",
    secret="secreto-editor",
    exp=None,
):
    payload = {
        "key": key,
        "getUrl": get_url,
        "putUrl": put_url,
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
        self.assertEqual(payload["getUrl"], "https://r2.example/get")
        self.assertIsNone(editor._preview_token_valido(valido + "x"))
        self.assertIsNone(editor._preview_token_valido(_token(exp=int(time.time() * 1000) - 1)))
        self.assertIsNone(editor._preview_token_valido(_token(get_url="ftp://r2.example/get")))

    def test_acepta_tokens_de_documento_final(self):
        claves = (
            "documentos/123e4567-e89b-12d3-a456-426614174000.pdf",
            "1797026626267-Guion_Video_Clusteres.pdf",
            "1797004272887-Caña-de-azúcar.pdf",
            "documentos/FINAL.PDF",
        )
        for clave in claves:
            with self.subTest(key=clave):
                payload = editor._preview_token_valido(_token(key=clave))
                self.assertIsNotNone(payload)
                self.assertEqual(payload["key"], clave)

    def test_rechaza_claves_pdf_invalidas(self):
        claves = (
            "",
            "documentos/123e4567-e89b-12d3-a456-426614174000",
            "documentos/123e4567-e89b-12d3-a456-426614174000.txt",
            "/documentos/123e4567-e89b-12d3-a456-426614174000.pdf",
            "../secretos/final.pdf",
            "documentos/../final.pdf",
        )
        for clave in claves:
            with self.subTest(key=clave):
                self.assertIsNone(editor._preview_token_valido(_token(key=clave)))

    def test_sirve_el_pdf_desde_la_url_firmada(self):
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
        self.assertEqual(urlopen.call_args.args[0], "https://r2.example/get")

    def test_guarda_el_pdf_editado_en_la_url_firmada(self):
        token = _token()
        with patch.object(editor.urllib.request, "urlopen") as urlopen:
            urlopen.return_value.__enter__.return_value = FakeResponse(b"{}", 200, "application/json")
            res = self.client.post(
                f"/api/preview/save?token={token}",
                headers=self.headers,
                data=b"%PDF-1.4 editado",
                content_type="application/pdf",
            )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json(), {"ok": True, "key": "previews/abc-123.pdf"})
        req = urlopen.call_args.args[0]
        self.assertEqual(req.full_url, "https://r2.example/put")
        self.assertEqual(req.get_method(), "PUT")
        self.assertEqual(req.data, b"%PDF-1.4 editado")

    def test_guarda_el_pdf_editado_con_token_de_documento_final(self):
        key = "documentos/123e4567-e89b-12d3-a456-426614174000.pdf"
        token = _token(key=key)
        with patch.object(editor.urllib.request, "urlopen") as urlopen:
            urlopen.return_value.__enter__.return_value = FakeResponse(b"{}", 200, "application/json")
            res = self.client.post(
                f"/api/preview/save?token={token}",
                headers=self.headers,
                data=b"%PDF-1.4 documento final",
                content_type="application/pdf",
            )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json(), {"ok": True, "key": key})
        req = urlopen.call_args.args[0]
        self.assertEqual(req.full_url, "https://r2.example/put")
        self.assertEqual(req.get_method(), "PUT")
        self.assertEqual(req.data, b"%PDF-1.4 documento final")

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
