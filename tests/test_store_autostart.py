from unittest import TestCase
from unittest.mock import MagicMock, patch

from app.core import autostart


class StoreAutostartTests(TestCase):
    def setUp(self):
        autostart.registry_startup_available.cache_clear()
        self.addCleanup(autostart.registry_startup_available.cache_clear)

    def test_registry_startup_requires_an_unpacked_process(self):
        cases = [(autostart.APPMODEL_ERROR_NO_PACKAGE, True), (122, False), (87, False)]
        for status, available in cases:
            with self.subTest(status=status), patch.object(
                autostart, "_package_status", return_value=status
            ):
                autostart.registry_startup_available.cache_clear()
                self.assertIs(autostart.registry_startup_available(), available)

    def test_package_query_uses_the_size_query_without_a_buffer(self):
        api = MagicMock(return_value=122)
        with patch.object(autostart.ctypes, "WinDLL", create=True) as dll:
            dll.return_value.GetCurrentPackageFullName = api
            self.assertEqual(autostart._package_status(), 122)
        dll.assert_called_once_with("kernel32")
        self.assertIsNone(api.call_args.args[1])

    def test_packaged_process_never_touches_run_key(self):
        with patch.object(autostart, "_package_status", return_value=122), patch.object(
            autostart, "winreg"
        ) as registry:
            self.assertFalse(autostart.is_enabled())
            for enabled in (True, False):
                with self.assertRaises(OSError):
                    autostart.set_enabled(enabled)
            self.assertFalse(registry.mock_calls)

    def test_unavailable_package_query_does_not_enable_registry_startup(self):
        with patch.object(autostart, "_package_status", side_effect=OSError):
            self.assertFalse(autostart.registry_startup_available())

    def test_unpacked_process_keeps_registry_startup(self):
        with patch.object(
            autostart, "_package_status", return_value=autostart.APPMODEL_ERROR_NO_PACKAGE
        ), patch.object(autostart, "winreg") as registry:
            query_key = registry.OpenKey.return_value.__enter__.return_value
            registry.QueryValueEx.return_value = (autostart.command(), registry.REG_SZ)
            self.assertTrue(autostart.is_enabled())
            registry.QueryValueEx.assert_called_once_with(query_key, autostart.VALUE)

            create_key = registry.CreateKey.return_value.__enter__.return_value
            autostart.set_enabled(True)
            registry.SetValueEx.assert_called_once_with(
                create_key, autostart.VALUE, 0, registry.REG_SZ, autostart.command()
            )
            autostart.set_enabled(False)
            registry.DeleteValue.assert_any_call(create_key, autostart.VALUE)
