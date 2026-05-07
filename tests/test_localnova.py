"""
LocalNova - Test Suite
Unit tests for core modules.
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from localnova import (
    FrameworkDetector,
    PortAllocator,
    TrafficStats,
    ServiceManager,
    ConfigManager,
    LocalNovaCLI,
    VERSION,
    DEFAULT_PORT_RANGE,
)


class TestFrameworkDetector(unittest.TestCase):
    """Test framework detection logic."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_detect_nextjs(self):
        """Test Next.js detection via config file."""
        Path(self.tmpdir, "next.config.js").touch()
        detector = FrameworkDetector(self.tmpdir)
        result = detector.detect()
        self.assertEqual(result["name"], "next")

    def test_detect_vite(self):
        """Test Vite detection via config file."""
        Path(self.tmpdir, "vite.config.ts").touch()
        detector = FrameworkDetector(self.tmpdir)
        result = detector.detect()
        self.assertEqual(result["name"], "vite")

    def test_detect_nuxt(self):
        """Test Nuxt detection via config file."""
        Path(self.tmpdir, "nuxt.config.ts").touch()
        detector = FrameworkDetector(self.tmpdir)
        result = detector.detect()
        self.assertEqual(result["name"], "nuxt")

    def test_detect_astro(self):
        """Test Astro detection via config file."""
        Path(self.tmpdir, "astro.config.mjs").touch()
        detector = FrameworkDetector(self.tmpdir)
        result = detector.detect()
        self.assertEqual(result["name"], "astro")

    def test_detect_angular(self):
        """Test Angular detection via angular.json."""
        Path(self.tmpdir, "angular.json").touch()
        detector = FrameworkDetector(self.tmpdir)
        result = detector.detect()
        self.assertEqual(result["name"], "angular")

    def test_detect_django(self):
        """Test Django detection via manage.py."""
        Path(self.tmpdir, "manage.py").touch()
        detector = FrameworkDetector(self.tmpdir)
        result = detector.detect()
        self.assertEqual(result["name"], "django")

    def test_detect_from_package_json_deps(self):
        """Test detection from package.json dependencies."""
        pkg = {"name": "test-app", "dependencies": {"next": "14.0.0"}}
        Path(self.tmpdir, "package.json").write_text(json.dumps(pkg))
        detector = FrameworkDetector(self.tmpdir)
        result = detector.detect()
        self.assertEqual(result["name"], "next")

    def test_detect_generic(self):
        """Test generic fallback detection."""
        detector = FrameworkDetector(self.tmpdir)
        result = detector.detect()
        self.assertEqual(result["name"], "generic")

    def test_get_project_name_from_package(self):
        """Test project name extraction from package.json."""
        pkg = {"name": "my-awesome-app"}
        Path(self.tmpdir, "package.json").write_text(json.dumps(pkg))
        detector = FrameworkDetector(self.tmpdir)
        self.assertEqual(detector.get_project_name(), "my-awesome-app")

    def test_get_project_name_from_dir(self):
        """Test project name extraction from directory name."""
        detector = FrameworkDetector(self.tmpdir)
        name = Path(self.tmpdir).name
        self.assertEqual(detector.get_project_name(), name.lower().replace("_", "-").replace(" ", "-"))


class TestPortAllocator(unittest.TestCase):
    """Test port allocation logic."""

    def test_allocate_returns_int(self):
        allocator = PortAllocator(port_range=(50000, 50100))
        port = allocator.allocate()
        self.assertIsInstance(port, int)
        self.assertTrue(50000 <= port <= 50100)

    def test_allocate_unique_ports(self):
        allocator = PortAllocator(port_range=(50000, 50100))
        ports = set()
        for _ in range(10):
            port = allocator.allocate()
            ports.add(port)
        self.assertEqual(len(ports), 10)

    def test_release_port(self):
        allocator = PortAllocator(port_range=(50000, 50100))
        port = allocator.allocate()
        allocator.release(port)
        # Should be able to allocate again (may or may not get same port)
        new_port = allocator.allocate()
        self.assertIsInstance(new_port, int)


class TestTrafficStats(unittest.TestCase):
    """Test traffic statistics collection."""

    def test_record_and_summary(self):
        stats = TrafficStats()
        stats.record("GET", "/api/users", 200, 15.5, "myapp")
        stats.record("POST", "/api/users", 201, 45.2, "myapp")
        stats.record("GET", "/api/users", 404, 5.1, "myapp")

        summary = stats.get_summary()
        self.assertEqual(summary["total_requests"], 3)
        self.assertEqual(summary["status_codes"].get("200", summary["status_codes"].get(200)), 1)
        self.assertEqual(summary["status_codes"].get("201", summary["status_codes"].get(201)), 1)
        self.assertEqual(summary["status_codes"].get("404", summary["status_codes"].get(404)), 1)
        self.assertEqual(summary["methods"]["GET"], 2)
        self.assertEqual(summary["methods"]["POST"], 1)

    def test_empty_stats(self):
        stats = TrafficStats()
        summary = stats.get_summary()
        self.assertEqual(summary["total_requests"], 0)
        self.assertEqual(summary["requests_per_second"], 0)

    def test_reset(self):
        stats = TrafficStats()
        stats.record("GET", "/", 200, 10.0, "app")
        stats.reset()
        summary = stats.get_summary()
        self.assertEqual(summary["total_requests"], 0)


class TestServiceManager(unittest.TestCase):
    """Test service management."""

    def test_register_and_list(self):
        manager = ServiceManager()
        manager.register("myapp", 3000, "My App", "next", "/tmp/myapp")
        services = manager.list_services()
        self.assertEqual(len(services), 1)
        self.assertEqual(services[0]["domain"], "myapp")
        self.assertEqual(services[0]["port"], 3000)

    def test_unregister(self):
        manager = ServiceManager()
        manager.register("myapp", 3000)
        manager.unregister("myapp")
        services = manager.list_services()
        self.assertEqual(len(services), 0)

    def test_register_multiple(self):
        manager = ServiceManager()
        manager.register("app1", 3000, "App 1", "next")
        manager.register("app2", 3001, "App 2", "vite")
        manager.register("api", 8080, "API", "express")
        services = manager.list_services()
        self.assertEqual(len(services), 3)


class TestConfigManager(unittest.TestCase):
    """Test configuration management."""

    def test_default_config(self):
        config = ConfigManager()
        self.assertIsNotNone(config.get("proxy_port"))
        self.assertIsNotNone(config.get("port_range"))

    def test_set_and_get(self):
        config = ConfigManager()
        config.set("verbose", True)
        self.assertTrue(config.get("verbose"))

    def test_yaml_parse(self):
        config = ConfigManager()
        yaml_str = "proxy_port: 8080\nverbose: true\nport_range: [4000, 5000]"
        result = config._parse_simple_yaml(yaml_str)
        self.assertEqual(result["proxy_port"], 8080)
        self.assertTrue(result["verbose"])

    def test_yaml_to_string(self):
        config = ConfigManager()
        data = {"proxy_port": 8080, "verbose": True, "name": "test"}
        result = config._to_simple_yaml(data)
        self.assertIn("proxy_port: 8080", result)
        self.assertIn("verbose: true", result)


class TestVersion(unittest.TestCase):
    """Test version info."""

    def test_version_format(self):
        self.assertRegex(VERSION, r"^\d+\.\d+\.\d+$")


if __name__ == "__main__":
    unittest.main(verbosity=2)
