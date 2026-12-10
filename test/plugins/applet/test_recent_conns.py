from unittest import TestCase
from unittest.mock import MagicMock, patch

from blueman.plugins.applet.RecentConns import RecentConns


def _device(alias):
    device = MagicMock()
    device.__getitem__.side_effect = {"Adapter": "/org/bluez/hci0", "Address": "00:11:22:33:44:55"}.get
    device.display_name = alias
    return device


class TestRecentConnsAlias(TestCase):
    def setUp(self):
        self.plugin = RecentConns.__new__(RecentConns)
        self.plugin.parent = MagicMock()
        self.plugin.parent.Manager.get_adapter.return_value = {"Address": "AA:BB:CC:DD:EE:FF"}
        self.plugin._config = {"recent-connections": [
            {"adapter": "AA:BB:CC:DD:EE:FF", "address": "00:11:22:33:44:55", "alias": "Old", "uuid": "1"},
            {"adapter": "AA:BB:CC:DD:EE:FF", "address": "66:77:88:99:AA:BB", "alias": "Other", "uuid": "1"},
        ]}
        self.plugin._rebuild = MagicMock()

    def test_alias_changed(self):
        with patch("blueman.plugins.applet.RecentConns.Device", return_value=_device("New")):
            self.plugin.on_device_property_changed("/org/bluez/hci0/dev_00_11_22_33_44_55", "Alias", "New")
        aliases = [i["alias"] for i in self.plugin.get_option("recent-connections")]
        self.assertEqual(aliases, ["New", "Other"])
        self.plugin._rebuild.assert_called_once_with()

    def test_alias_unchanged(self):
        with patch("blueman.plugins.applet.RecentConns.Device", return_value=_device("Old")):
            self.plugin.on_device_property_changed("/org/bluez/hci0/dev_00_11_22_33_44_55", "Alias", "Old")
        self.plugin._rebuild.assert_not_called()

    def test_manager_up(self):
        self.plugin.parent.Manager.get_devices.return_value = [_device("New")]
        self.plugin.on_manager_state_changed(True)
        self.assertEqual(self.plugin.get_option("recent-connections")[0]["alias"], "New")
        self.plugin._rebuild.assert_called_once_with()
