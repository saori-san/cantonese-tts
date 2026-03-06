#!/usr/bin/env python3
"""Tests for email sender functionality."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from email_sender import EmailSender, MockEmailSender
from datetime import datetime


def test_email_sender_config_validation():
    """Test that email sender properly validates config."""
    print("\n" + "="*60)
    print("TEST: EmailSender Config Validation")
    print("="*60)
    
    sender = EmailSender()
    valid, msg = sender.validate_config()
    
    if not valid:
        print(f"✅ Correctly detected missing config")
        print(f"   Reason: {msg}")
        return True
    else:
        print(f"❌ Should have detected missing config")
        return False


def test_mock_sender_creates_log():
    """Test that mock sender actually writes to file."""
    print("\n" + "="*60)
    print("TEST: MockEmailSender Writes to Log")
    print("="*60)
    
    test_log = "/tmp/test_sent_emails.log"
    
    # Clean up from previous run
    if os.path.exists(test_log):
        os.remove(test_log)
    
    sender = MockEmailSender(log_file=test_log)
    success, msg = sender.send(
        "Test Subject",
        "Test body content",
        "<p>Test HTML</p>"
    )
    
    if not success:
        print(f"❌ Send failed: {msg}")
        return False
    
    # Check file exists and has content
    if not os.path.exists(test_log):
        print(f"❌ Log file not created: {test_log}")
        return False
    
    with open(test_log, 'r') as f:
        content = f.read()
    
    if "Test Subject" not in content:
        print(f"❌ Subject not found in log")
        return False
    
    if "Test body content" not in content:
        print(f"❌ Body not found in log")
        return False
    
    print(f"✅ Log file created and contains email data")
    print(f"   Log location: {test_log}")
    print(f"   Content preview: {content[:150]}...")
    
    # Cleanup
    os.remove(test_log)
    
    return True


def test_hourly_report_format():
    """Test hourly report has correct format."""
    print("\n" + "="*60)
    print("TEST: Hourly Report Format")
    print("="*60)
    
    sender = MockEmailSender(log_file="/tmp/test_hourly.log")
    
    test_cases = [
        ("更聰明", "Learning async patterns", "Studied Python asyncio"),
        ("更多技能", "Installed Stripe SDK", "Creating $9/month pricing"),
        ("信頼", "Fixed email config", "Added proper validation"),
        ("謀生", "Monetization plan", "$38k/year projection"),
    ]
    
    for direction, task, summary in test_cases:
        success, msg = sender.send_hourly_report(direction, task, summary)
        
        if not success:
            print(f"❌ {direction} report failed: {msg}")
            # Remove log file on failure
            try:
                os.remove("/tmp/test_hourly.log")
            except:
                pass
            return False
    
    # Check log content
    with open("/tmp/test_hourly.log", 'r') as f:
        content = f.read()
    
    # Verify all directions appear
    for direction, _, _ in test_cases:
        if f"Direction: {direction}" not in content:
            print(f"❌ Direction '{direction}' not in report")
            return False
    
    # Verify subject lines
    if "[Hourly] 更聰明" not in content:
        print(f"❌ Subject line format incorrect")
        return False
    
    print(f"✅ All 4 directions generated correct reports")
    
    # Cleanup
    os.remove("/tmp/test_hourly.log")
    
    return True


def test_integration_with_missing_config():
    """Test that missing config results in logging, not crash."""
    print("\n" + "="*60)
    print("TEST: Integration with Missing Config")
    print("="*60)
    
    # Save original state
    original_password = os.environ.get("ZOHO_PASSWORD", "")
    
    try:
        # Remove password from env
        if "ZOHO_PASSWORD" in os.environ:
            del os.environ["ZOHO_PASSWORD"]
        
        # Reload module to pick up new state
        import importlib
        from src import email_sender
        importlib.reload(email_sender)
        
        from src.email_sender import get_sender
        
        sender = get_sender(use_mock=False)  # Try to use real sender
        
        # Should fall back to mock
        if not isinstance(sender, MockEmailSender):
            print(f"❌ Did not fall back to MockEmailSender")
            return False
        
        print(f"✅ Correctly falls back to MockEmailSender when config missing")
        print(f"   Sender type: {type(sender).__name__}")
        
        return True
        
    finally:
        # Restore original state
        if original_password:
            os.environ["ZOHO_PASSWORD"] = original_password


def test_edge_cases():
    """Test edge cases - empty strings, special chars, etc."""
    print("\n" + "="*60)
    print("TEST: Edge Cases")
    print("="*60)
    
    sender = MockEmailSender(log_file="/tmp/test_edge.log")
    
    edge_cases = [
        ("", "Empty subject"),
        ("Special: <>&\"'", "Special characters"),
        ("日本語テスト", "Unicode"),
        ("A" * 200, "Very long subject"),
    ]
    
    passed = 0
    for subject, description in edge_cases:
        try:
            success, msg = sender.send(subject, f"Body for: {description}")
            if success:
                print(f"✅ {description}: OK")
                passed += 1
            else:
                print(f"⚠️  {description}: {msg}")
        except Exception as e:
            print(f"❌ {description}: Exception - {e}")
    
    # Cleanup
    try:
        os.remove("/tmp/test_edge.log")
    except:
        pass
    
    print(f"\nPassed {passed}/{len(edge_cases)} edge cases")
    return passed == len(edge_cases)


def run_all_tests():
    """Run all tests and report results."""
    tests = [
        ("Config Validation", test_email_sender_config_validation),
        ("Mock Sender Logging", test_mock_sender_creates_log),
        ("Hourly Report Format", test_hourly_report_format),
        ("Missing Config Fallback", test_integration_with_missing_config),
        ("Edge Cases", test_edge_cases),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            results.append((name, False))
            print(f"\nTest '{name}' crashed: {e}")
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {name}")
    
    print(f"\n{passed_count}/{total_count} tests passed")
    
    return passed_count == total_count


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)