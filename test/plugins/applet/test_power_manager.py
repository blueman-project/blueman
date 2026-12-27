from unittest import TestCase
from unittest.mock import MagicMock, patch

from blueman.plugins.applet.PowerManager import PowerManager, PowerStateHandler


def _adapter(powered):
    adapter = MagicMock()
    adapter.__getitem__.side_effect = {"Powered": powered}.get
    return adapter


class TestManagerStateChanged(TestCase):
    def setUp(self):
        self.handler = MagicMock()
        self.handler.on_power_state_query.return_value = PowerManager.State.ON
        self.handler.on_power_state_change_requested.side_effect = lambda _manager, _state, cb: cb(True)
        self.plugin = PowerManager.__new__(PowerManager)
        self.plugin.parent = MagicMock()
        self.plugin.parent.Plugins.get_loaded_plugins.side_effect = \
            lambda protocol: [self.handler] if protocol is PowerStateHandler else []
        self.plugin.item = MagicMock()
        self.plugin._emit_dbus_signal = MagicMock()
        self.plugin.adapter_state = True
        self.plugin.current_state = True
        self.plugin.request_in_progress = False

    def _start(self, adapters):
        self.plugin.parent.Manager.get_adapters.return_value = adapters
        with patch("blueman.plugins.applet.PowerManager.GLib") as glib:
            self.plugin.on_manager_state_changed(True)
            _delay, callback = glib.timeout_add.call_args.args
            self.assertFalse(callback())

    def test_no_adapter(self):
        self._start([])
        self.handler.on_power_state_change_requested.assert_not_called()
        self.assertFalse(self.plugin.get_bluetooth_status())

    def test_adapter_added_later_is_not_powered_on(self):
        self._start([])
        with patch("blueman.plugins.applet.PowerManager.Adapter") as adapter:
            self.plugin.on_adapter_added("/org/bluez/hci0")
        adapter.return_value.set.assert_called_once_with("Powered", False)

    def test_adapter_off(self):
        self._start([_adapter(False)])
        self.handler.on_power_state_change_requested.assert_called_once()
        self.assertIs(self.handler.on_power_state_change_requested.call_args.args[1], False)

    def test_adapter_on(self):
        self._start([_adapter(True)])
        self.handler.on_power_state_change_requested.assert_not_called()
        self.assertTrue(self.plugin.get_bluetooth_status())
