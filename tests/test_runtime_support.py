"""Tests for supported Linux and macOS CPython 3.12+ runtime checks."""

from __future__ import annotations

import io
import json
import sys
import types
import unittest
from contextlib import redirect_stdout
from unittest import mock

from grid_horizons import cli, coordinator, lab


class RuntimeSupportTests(unittest.TestCase):
    def _run_entry(
        self,
        entry,
        argv: list[str],
        *,
        platform_name: str,
        implementation: str,
        version_info: tuple[int, int, int],
    ) -> tuple[int, dict]:
        buf = io.StringIO()
        impl = types.SimpleNamespace(
            name=implementation,
            cache_tag=sys.implementation.cache_tag,
        )
        with (
            mock.patch.object(sys, "platform", platform_name),
            mock.patch.object(sys, "implementation", impl),
            mock.patch.object(sys, "version_info", version_info),
            redirect_stdout(buf),
        ):
            code = entry(argv)
        return code, json.loads(buf.getvalue())

    def test_accepts_linux_and_macos_cpython_312_and_newer(self) -> None:
        supported = (
            ("linux", "cpython", (3, 12, 14)),
            ("linux", "cpython", (3, 13, 2)),
            ("darwin", "cpython", (3, 12, 8)),
            ("darwin", "cpython", (3, 13, 1)),
        )
        for platform_name, impl, version in supported:
            with self.subTest(platform=platform_name, version=version):
                code, payload = self._run_entry(
                    cli.main,
                    ["identity"],
                    platform_name=platform_name,
                    implementation=impl,
                    version_info=version,
                )
                self.assertEqual(code, 0, payload)
                self.assertIn("implementation_sha256", payload)

                lab_code, lab_payload = self._run_entry(
                    lab.main,
                    ["identity"],
                    platform_name=platform_name,
                    implementation=impl,
                    version_info=version,
                )
                self.assertEqual(lab_code, 0, lab_payload)
                self.assertIn("build", lab_payload)

    def test_rejects_unsupported_os_python_version_or_implementation(self) -> None:
        unsupported = (
            ("win32", "cpython", (3, 12, 14)),
            ("linux", "cpython", (3, 11, 9)),
            ("darwin", "cpython", (3, 11, 9)),
            ("linux", "pypy", (3, 12, 0)),
        )
        for platform_name, impl, version in unsupported:
            with self.subTest(platform=platform_name, impl=impl, version=version):
                code, payload = self._run_entry(
                    cli.main,
                    ["identity"],
                    platform_name=platform_name,
                    implementation=impl,
                    version_info=version,
                )
                self.assertEqual(code, 2, payload)
                self.assertEqual(payload.get("state"), "UNSUPPORTED_ENVIRONMENT")

                lab_code, lab_payload = self._run_entry(
                    lab.main,
                    ["identity"],
                    platform_name=platform_name,
                    implementation=impl,
                    version_info=version,
                )
                self.assertEqual(lab_code, 2, lab_payload)
                self.assertEqual(lab_payload.get("state"), "REJECTED")
                self.assertIn("supported environment", lab_payload.get("error", ""))

    def test_peak_rss_uses_platform_units(self) -> None:
        # getrusage reports ru_maxrss in KiB on Linux and in bytes on macOS.
        usage = types.SimpleNamespace(ru_maxrss=1000)
        with mock.patch.object(coordinator.resource, "getrusage", return_value=usage):
            for platform_name, expected in (("linux", 1024000), ("darwin", 1000)):
                with self.subTest(platform=platform_name), \
                        mock.patch.object(sys, "platform", platform_name):
                    self.assertEqual(coordinator._peak_rss_bytes(), expected)


if __name__ == "__main__":
    unittest.main()
