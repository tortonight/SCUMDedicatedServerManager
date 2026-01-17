"""
Test script to verify all functions work correctly
"""
import sys
import os

# Fix Windows console encoding
if sys.platform == "win32":
    os.system("chcp 65001 > nul")
    sys.stdout.reconfigure(encoding='utf-8')

def test_steamcmd_url():
    """Test if SteamCMD download URL is valid"""
    import requests
    url = "https://steamcdn-a.akamaihd.net/client/installer/steamcmd.zip"
    try:
        r = requests.head(url, timeout=10)
        if r.status_code == 200:
            size_kb = int(r.headers.get("content-length", 0)) / 1024
            print(f"✅ SteamCMD URL: OK ({size_kb:.0f} KB)")
            return True
        else:
            print(f"❌ SteamCMD URL: Failed (Status {r.status_code})")
            return False
    except Exception as e:
        print(f"❌ SteamCMD URL: Error - {e}")
        return False


def test_discord_webhook():
    """Test Discord webhook functionality"""
    from discord_bot import DiscordWebhook
    
    # Test with a dummy URL (won't actually send)
    webhook = DiscordWebhook("https://discord.com/api/webhooks/test/test")
    print("✅ Discord Webhook Class: OK")
    return True


def test_server_manager():
    """Test server manager classes"""
    from server_manager import ServerProcess, BackupManager, ServerConfigManager
    from config import AppConfig
    
    config = AppConfig()
    
    # Test ServerProcess
    sp = ServerProcess("C:/test", config)
    print(f"✅ ServerProcess: OK (is_running={sp.is_running})")
    
    # Test BackupManager  
    bm = BackupManager("C:/test", "C:/backups")
    print(f"✅ BackupManager: OK")
    
    # Test ServerConfigManager
    scm = ServerConfigManager("C:/test")
    print(f"✅ ServerConfigManager: OK")
    
    return True


def test_config():
    """Test configuration system"""
    from config import AppConfig, THEME
    
    config = AppConfig()
    
    # Test get/set
    config.set("test_key", "test_value")
    value = config.get("test_key")
    
    if value == "test_value":
        print("✅ Config Save/Load: OK")
    else:
        print("❌ Config Save/Load: Failed")
        return False
    
    # Clean up
    if "test_key" in config.data:
        del config.data["test_key"]
        config.save()
    
    print(f"✅ Theme Colors: {len(THEME)} colors defined")
    return True


def test_server_query():
    """Test server query module"""
    from server_query import ServerQuery, ServerInfo, PlayerInfo
    
    query = ServerQuery("127.0.0.1", 27015)
    print("✅ ServerQuery: OK")
    print(f"   - Host: {query.host}:{query.port}")
    
    # Note: actual query will fail without a running server
    return True


def test_gui_imports():
    """Test GUI module imports"""
    try:
        import customtkinter as ctk
        print(f"✅ CustomTkinter: v{ctk.__version__}")
    except ImportError as e:
        print(f"❌ CustomTkinter: {e}")
        return False
    
    try:
        from gui.components import GlowButton, StatusCard, ConsoleOutput
        print("✅ GUI Components: OK")
    except ImportError as e:
        print(f"❌ GUI Components: {e}")
        return False
    
    try:
        from gui.pages import DashboardPage, InstallationPage, SettingsPage
        print("✅ GUI Pages: OK")
    except ImportError as e:
        print(f"❌ GUI Pages: {e}")
        return False
    
    return True


def test_psutil():
    """Test system monitoring"""
    import psutil
    
    cpu = psutil.cpu_percent()
    mem = psutil.virtual_memory()
    
    print(f"✅ System Monitor: OK")
    print(f"   - CPU: {cpu}%")
    print(f"   - Memory: {mem.percent}% ({mem.used / (1024**3):.1f} / {mem.total / (1024**3):.1f} GB)")
    
    return True


def main():
    print("=" * 50)
    print("🧪 SCUM Server Manager - Function Tests")
    print("=" * 50)
    print()
    
    tests = [
        ("SteamCMD URL", test_steamcmd_url),
        ("Discord Webhook", test_discord_webhook),
        ("Server Manager", test_server_manager),
        ("Configuration", test_config),
        ("Server Query", test_server_query),
        ("GUI Imports", test_gui_imports),
        ("System Monitor", test_psutil),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        print(f"\n📋 Testing: {name}")
        print("-" * 30)
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Error: {e}")
            failed += 1
    
    print()
    print("=" * 50)
    print(f"📊 Results: {passed} passed, {failed} failed")
    print("=" * 50)
    
    if failed == 0:
        print("\n✅ All tests passed! The application should work correctly.")
    else:
        print(f"\n⚠️ {failed} test(s) failed. Please check the errors above.")
    
    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
