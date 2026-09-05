"""Tests for Vercel Serverless Function entrypoint."""

import io
import json
import unittest
from unittest.mock import MagicMock
from api.index import handler


class TestVercelAPI(unittest.TestCase):
    """Test Vercel Serverless Handler."""

    def test_get_health_check(self):
        """Test GET / health check endpoint."""
        # Mock request socket and wfile
        req = MagicMock()
        client_address = ("127.0.0.1", 12345)
        server = MagicMock()

        # Instantiate handler with mocked components
        inst = handler.__new__(handler)
        inst.rfile = io.BytesIO(b"")
        inst.wfile = io.BytesIO()
        inst.headers = {}
        inst.command = "GET"
        inst.path = "/"
        inst.request_version = "HTTP/1.1"
        inst.requestline = "GET / HTTP/1.1"
        inst.request = req
        inst.client_address = client_address
        inst.server = server

        # Call do_GET
        inst.do_GET()

        response_bytes = inst.wfile.getvalue()
        # Should contain status 200 header and JSON body
        self.assertIn(b"200", response_bytes)
        self.assertIn(b"online", response_bytes)
        self.assertIn(b"Cambodia NSAF", response_bytes)


if __name__ == "__main__":
    unittest.main()
