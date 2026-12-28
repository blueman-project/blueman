from unittest import TestCase
from unittest.mock import MagicMock, call, patch

from blueman.plugins.applet.PowerManager import PowerManager


class TestPowerManagerMixedAdapters(TestCase):
    def setUp(self):
        self.plugin = PowerManager.__new__(PowerManager)
        self.plugin.parent = MagicMock()
        self.plugin.parent.Manager.get_adapters.return_value = [{"Powered": False}, {"Powered": True}]

    def test_one_adapter_powered(self):
        self.assertTrue(self.plugin.get_adapter_state())

    def test_start_does_not_lift_killswitch_block(self):
        handler = MagicMock()
        handler.on_power_state_query.return_value = PowerManager.State.OFF
        self.plugin.parent.Plugins.get_loaded_plugins.return_value = [handler]
        self.plugin.request_power_state = MagicMock()
        with patch("blueman.plugins.applet.PowerManager.GLib.timeout_add", lambda _ms, func: func()):
            self.plugin.on_manager_state_changed(True)
        self.assertNotIn(call(True), self.plugin.request_power_state.call_args_list)
