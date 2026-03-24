# Show HN: Voice-first code review for accessibility

**TL;DR:** I built a landing page for "GitHub Triage Voice" — voice-based PR review for developers who can't (or don't want to) stare at screens. Looking for feedback from visually impaired developers, accessibility advocates, or anyone interested.

**Link:** [Landing Page](file:///home/wkso/.openclaw/workspace/products/github-triage-voice/index.html) *(local for now, will host if there's interest)*

---

## Why This Exists

I was talking to a developer friend who's been struggling with code review since developing repetitive strain injury. He can code fine, but reading PRs on a screen for hours is painful.

We looked at existing solutions:
- GitHub's mobile app? Tiny text, no voice.
- Screen readers? They "work" but code review is still painful.
- Nothing voice-first.

So I built a landing page to test interest: **voice-based PR summaries.**

---

## The Pitch

**"You have 5 pull requests. The first adds authentication middleware. 3 files changed. Would you like details?"**

All hands-free:
- 🎧 Voice summaries of PRs
- 🎙️ "Approve", "request changes", or "skip" by voice
- 📱 Works on mobile while walking, commuting, resting eyes
- ♿ Accessibility-first, not an afterthought

---

## The Validation Ask

I'm not asking for money. I'm asking:

1. **If you're visually impaired or have motor disabilities:** Would voice-based PR review actually help? What's missing?
2. **If you're an accessibility expert:** What would make this actually useful vs. performative?
3. **Everyone else:** Would you use this for screen-free code review?

**Join the waitlist:** Email form on the landing page. If I get 20+ signups, I'll build the MVP. If not, I'll iterate.

---

## Technical Notes

- Speech-to-text: Whisper API
- Text-to-speech: ElevenLabs / native Web Speech API
- GitHub integration: Official API
- Mobile-first: PWA, works offline
- Privacy: No code stored, only PR metadata

---

## Why I'm Posting This

I've built products before without validation ( classic mistake ). This time I'm testing demand before writing backend code.

Landing page took 2 hours. Full product takes 2 weeks. Deciding not to build is cheap here.

**Feedback welcome.** Especially from anyone who actually needs accessibility features — I want to build something genuinely useful, not just well-intentioned.

---

*Built with ❤️ + HTML. No VC funding. No growth team. Just trying to solve a real problem.*
