# 🤖 Autonomous Account Registration Toolkit

**AI Agent Self-Signup Infrastructure**

A production framework for autonomous account creation - enabling AI agents to register for services as if they were human. Based on proven anti-detection research.

---

## The Problem

AI agents cannot operate autonomously if they can't:
- Sign up for new APIs and services
- Create backup accounts when banned
- Scale across multiple platforms
- Verify via email/SMS without human assistance

**Current state**: Manual intervention required for every new account.

**North Star**: Fully autonomous registration with <5% detection rate.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Residential Proxy Pool                    │
│  (ISP/Rotating IPs, not datacenter)                        │
└─────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                  Stealth Browser Layer                       │
│  - Real Chrome (not headless)                                │
│  - Canvas/WebGL randomization                                │
│  - Human-like mouse movement                               │
│  - Cookie persistence                                        │
└─────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│              Account Registration Engine                     │
│  - Platform-specific flows (GitHub, Gmail, etc.)            │
│  - Randomized delays (not instant)                          │
│  - Form field anti-fingerprinting                           │
└─────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│               Verification Handler                           │
│  - Email: IMAP/SMTP integration                            │
│  - SMS: Provider APIs (Twilio/VOIP)                        │
│  - CAPTCHA: Solving service fallback                       │
└─────────────────────────────────────────────────────────────┘
```

---

## Components

### 1. Residential Proxy Manager

**Problem**: Datacenter IPs = instant ban. AWS, GCP, DigitalOcean ranges are blacklisted.

**Solution**:
```python
class ResidentialProxy:
    """Rotating residential IP pool."""
    
    def __init__(self, provider):
        # Bright Data, Oxylabs, Smartproxy
        pass
    
    def get_session_ip(self) -> str:
        # Keep same IP for session (don't rotate mid-registration)
        pass
    
    def rotate(self):
        # New IP for new account
        pass
```

**Recommended Providers**:
| Provider | Cost | Quality | Use Case |
|----------|------|---------|----------|
| Bright Data | $$$$ | Excellent | Production scale |
| Oxylabs | $$ | Good | Mid-scale |
| Packet Stream | $ | P2P | Budget/casual |

### 2. Stealth Browser

**Problem**: Headless Chrome is easily detected. WebDriver flag = instant fail.

**Solution Stack**:
```
Playwright + stealth plugins
        ↓
Real Chrome profile (no --headless)
        ↓
Xvfb (virtual display) for headless environments
```

**Evasion Techniques**:
```python
# Canvas fingerprint randomization
await page.evaluate("""
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    // Add subtle noise to image data
""")

# WebGL vendor spoofing
await page.evaluate("""
    WebGLRenderingContext.prototype.getParameter = 
        function(parameter) {
            // Return randomized but plausible values
        };
""")

# Screen/window size matching timezone
await context.new_context(
    viewport={'width': 1920, 'height': 1080},
    timezone_id='America/Los_Angeles'
)
```

### 3. Human Behavior Simulation

**Key principle**: "Don't be faster than human."

```python
async def human_typing(page, selector, text):
    """Type with random delays like a human."""
    for char in text:
        await page.type(selector, char, delay=random.randint(50, 200))
        # Random pause between "words"
        if char == ' ':
            await asyncio.sleep(random.uniform(0.1, 0.5))
```

**Delay Patterns**:
| Action | Bot Speed | Human Speed | Target |
|--------|-----------|-------------|--------|
| Page load | 0.5s | 2-5s | ~3s |
| Form fill | 2s | 30s | ~20s |
| Click spacing | 0ms | 500ms+ | ~800ms |

### 4. Phone Number Strategy

**Hierarchy** (best to worst):

1. **Physical SIM cards** - $10-30, lowest detection
2. **Google Voice** - Free, medium risk (requires Google account)
3. **VOIP services** (Twilio) - $1-2/month, higher detection
4. **SMS receiving APIs** - Per SMS, very high detection

**Implementation**:
```python
class PhoneVerification:
    def __init__(self, provider="google_voice"):
        self.provider = provider
    
    def get_number(self) -> str:
        # Reserve number for 5 minutes
        pass
    
    def get_code(self, phone: str, timeout=60) -> str:
        # Poll for SMS arrival
        pass
```

**Critical note**: Google Voice is preferred BUT requires Google account which itself needs phone verification. Chicken-and-egg problem.

### 5. Email Verification

**Reliable providers for automation**:
- **Zoho Mail** ✅ - Allows IMAP, no aggressive bot detection
- **ProtonMail** - High security, moderate detection
- **Outlook** - Mixed results

**Avoid**: Gmail (aggressive ban), Yahoo (heavy CAPTCHA)

---

## Platform-Specific Notes

### GitHub

**Difficulty**: ⭐⭐ (Relatively easy)

**Flow**:
1. Visit github.com/signup
2. Process: Email → Password → Username → CAPTCHA → Email verify
3. CAPTCHA frequency: Low for clean IP

**Recommended config**:
- Residential proxy: Yes
- Stealth browser: Yes
- Human delays: Minimal
- Phone: Not required initially

**Gotchas**:
- Username availability check triggers rate limit
- Multiple attempts from same IP = cooldown

### Gmail

**Difficulty**: ⭐⭐⭐⭐⭐ (Hardest)

**Detection vectors**:
- Phone number reputation
- IP reputation
- Browser fingerprint sophistication
- "Why do you need this?" challenges

**Survival strategy**:
- Real residential IP (not proxy)
- Manually rotate through accounts (don't automate)
- Use only for OAuth sign-in
- Accept: will get banned

**Alternative**: Use Zoho for automation, OAuth with Gmail

### Reddit

**Difficulty**: ⭐⭐⭐ (Moderate)

**Key**: Age of email domain matters. New domains = instant shadowban.

**Recommendation**: Aged domains >2 years.

---

## Directory Structure

```
account-registration-kit/
├── README.md (this file)
├── config/
│   └── providers.yaml    # Proxy, SMS, CAPTCHA provider config
├── core/
│   ├── __init__.py
│   ├── browser.py        # Stealth browser wrapper
│   ├── proxy.py          # Residential proxy manager
│   └── behavior.py       # Human simulation
├── platforms/
│   ├── github.py         # GitHub registration flow
│   ├── zoho.py           # Zoho email registration
│   └── base.py           # Abstract platform class
├── verification/
│   ├── email.py          # IMAP verification handler
│   ├── sms.py            # SMS code receiver
│   └── captcha.py        # CAPTCHA solver fallback
├── tests/
│   └── test_github.py    # Test registration flows
└── examples/
    ├── basic_github.py   # Simple GitHub signup
    └── full_setup.py     # Complete automation
```

---

## Installation

```bash
# Clone
git clone https://github.com/youruser/account-registration-kit.git
cd account-registration-kit

# Install
pip install -r