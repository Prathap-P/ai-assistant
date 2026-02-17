#!/usr/bin/env python3
"""Test script to verify macOS permissions and pyautogui functionality."""

import sys

def test_imports():
    """Test if all required packages are installed."""
    print("Testing imports...")
    try:
        import pyautogui
        import PIL
        from pynput import keyboard
        print("✅ All packages imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Run: pip install -r requirements.txt")
        return False


def test_screen_capture():
    """Test screen capture."""
    print("\nTesting screen capture...")
    try:
        import pyautogui
        width, height = pyautogui.size()
        print(f"✅ Screen size: {width}x{height}")
        
        screenshot = pyautogui.screenshot()
        print(f"✅ Screenshot captured: {screenshot.size}")
        return True
    except Exception as e:
        print(f"❌ Screen capture failed: {e}")
        print("You may need to grant Screen Recording permission:")
        print("System Preferences → Security & Privacy → Privacy → Screen Recording")
        return False


def test_mouse_control():
    """Test mouse control."""
    print("\nTesting mouse control...")
    try:
        import pyautogui
        x, y = pyautogui.position()
        print(f"✅ Current mouse position: ({x}, {y})")
        
        print("Moving mouse slightly (you should see it move)...")
        new_x, new_y = x + 10, y + 10
        pyautogui.moveTo(new_x, new_y, duration=0.5)
        
        # Move back
        pyautogui.moveTo(x, y, duration=0.5)
        print("✅ Mouse control working")
        return True
    except Exception as e:
        print(f"❌ Mouse control failed: {e}")
        print("You may need to grant Accessibility permission:")
        print("System Preferences → Security & Privacy → Privacy → Accessibility")
        return False


def test_keyboard_listener():
    """Test keyboard listener."""
    print("\nTesting keyboard listener...")
    try:
        from pynput import keyboard
        
        listener = keyboard.Listener(
            on_press=lambda key: None,
            on_release=lambda key: None
        )
        listener.start()
        listener.stop()
        
        print("✅ Keyboard listener working")
        return True
    except Exception as e:
        print(f"❌ Keyboard listener failed: {e}")
        return False


def main():
    """Run all tests."""
    print("="*60)
    print("macOS Permissions & PyAutoGUI Test")
    print("="*60)
    
    results = []
    results.append(("Imports", test_imports()))
    results.append(("Screen Capture", test_screen_capture()))
    results.append(("Mouse Control", test_mouse_control()))
    results.append(("Keyboard Listener", test_keyboard_listener()))
    
    print("\n" + "="*60)
    print("Test Results:")
    print("="*60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{name}: {status}")
    
    print("="*60)
    
    if all(result[1] for result in results):
        print("\n✅ All tests passed! You're ready to run the agent.")
        return 0
    else:
        print("\n❌ Some tests failed. Please fix the issues above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
