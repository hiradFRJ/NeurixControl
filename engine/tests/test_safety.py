from app.security import is_loopback_address
from app.tools import requires_approval

def test_loopback_access():
    assert is_loopback_address("127.0.0.1")
    assert is_loopback_address("::1")
    assert not is_loopback_address("192.168.1.20")
    assert not is_loopback_address("example.com")
    assert not is_loopback_address(None)

def test_mutating_tools_require_approval():
    assert not requires_approval("computer_screenshot")
    for name in ("computer_click","computer_type_text","computer_open_url","computer_launch_app","computer_hotkey","computer_scroll"):
        assert requires_approval(name)
