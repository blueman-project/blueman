from unittest import TestCase
from unittest.mock import patch

from blueman.main.indicators.StatusNotifierItem import MenuService


class TestMenuService(TestCase):
    def test_group_properties_include_root(self) -> None:
        with patch("blueman.main.indicators.StatusNotifierItem.Gio.bus_get_sync"), \
             patch("blueman.main.indicators.StatusNotifierItem.GLib.timeout_add"):
            service = MenuService(lambda *args: None)
        service.set_items([{"id": 1, "text": "Item", "icon_name": "x", "sensitive": True}])

        get_group_properties = service._methods["GetGroupProperties"][2]
        self.assertEqual([idx for idx, _props in get_group_properties([0, 256], [])], [0, 256])
