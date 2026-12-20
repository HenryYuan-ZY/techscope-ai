"""Check the new local setup helpers without requiring a Windows desktop."""

from hashlib import sha256
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
import unittest

from local_dashboard import available_port
from windows_model import Asset, download, verify


class LocalToolsTests(unittest.TestCase):
    def test_occupied_port_is_rejected(self):
        with socket.socket() as existing:
            existing.bind(("127.0.0.1", 0))
            existing.listen()
            port = existing.getsockname()[1]
            with self.assertRaisesRegex(OSError, "occupied or unavailable"):
                available_port(port, port)

    def test_correct_asset_is_saved_and_bad_existing_copy_replaced(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            official = root / "source"
            data = b"verified example"
            official.write_bytes(data)
            asset = Asset("fixture.gguf", official.as_uri(), len(data), sha256(data).hexdigest())
            cache = root / "cache"
            cache.mkdir()
            (cache / asset.filename).write_bytes(b"bad")
            actual = download(asset, cache)
            self.assertEqual(actual.read_bytes(), data)
            verify(actual, asset)
            self.assertFalse(any(cache.glob("*.part")))

    def test_mismatched_download_is_not_promoted(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            official = root / "source"
            official.write_bytes(b"bad")
            asset = Asset("fixture.gguf", official.as_uri(), 3, sha256(b"yes").hexdigest())
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                download(asset, root / "cache")
            self.assertEqual(list((root / "cache").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
