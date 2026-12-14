import weakref
from unittest import TestCase
from unittest.mock import Mock, patch

from gi.repository import Gio, GLib

from blueman.bluez.Device import Device
from blueman.bluez.Manager import Manager
from blueman.gobject import SingletonGObjectMeta


class TestManager(TestCase):
    def test_metaclass(self):
        self.assertIsInstance(Manager, SingletonGObjectMeta)

    @patch.object(Gio.DBusProxy, "new_for_bus_sync")
    def test_removed_device_is_not_reused(self, new_proxy):
        path = "/org/bluez/hci0/dev_00_11_22_33_44_55"
        proxy = Gio.DBusProxy(g_object_path=path, g_interface_name="org.bluez.Device1")
        new_proxy.return_value = proxy
        obj = Mock()
        obj.get_interface.side_effect = lambda name: proxy if name == "org.bluez.Device1" else None
        manager = Mock()

        Manager._on_object_removed(manager, None, obj)
        new_proxy.assert_not_called()

        device = Device(obj_path=path)
        self.assertIs(Device(obj_path=path), device)
        self.addCleanup(Device.discard, path)
        aliases = []
        device.connect_signal("property-changed", lambda _, key, value, path: aliases.append(value))
        Manager._on_object_removed(manager, None, obj)

        changed = GLib.Variant("a{sv}", {"Alias": GLib.Variant("s", "Headphones")})
        proxy.emit("g-properties-changed", changed, [])
        self.assertEqual(aliases, ["Headphones"])

        ref = weakref.ref(device)
        del device
        self.assertIsNone(ref())
        proxy.emit("g-properties-changed", changed, [])
        self.assertEqual(aliases, ["Headphones"])
        Device(obj_path=path)
        self.assertEqual(new_proxy.call_count, 2)
