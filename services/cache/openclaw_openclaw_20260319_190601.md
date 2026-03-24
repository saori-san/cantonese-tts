# Issue Report: openclaw/openclaw
Total: 30

## BUGS: 18
- #50591: fix(whatsapp): reduce stale-socket message loss with active health pin
- #50589: fix: treat HTTP 4xx as permanent delivery errors, exclude 408
- #50587: fix(reply): pass inbound images from MediaPaths to agent as ImageConte
- #50586: fix(exec): use gbk encoding for Windows cmd.exe wrapper [AI-assisted]
- #50585: [Bug] Web Dashboard model switcher sends wrong provider prefix (ollama
- #50581: [Bug]: Docker: Matrix plugin still fails with missing module error aft
- #50580: [Bug]: trusted-proxy gateway auth works for Control UI but cron/tool c
- #50579: [Bug]: Chat UI Voice Input button not responsive.

## FEATURES: 6
- #50584: feat(hooks): add LLM synthesis mode and canonical daily file for sessi
- #50583: [Feature]:  Composer 2 model support
- #50567: fix(diagnostics-otel): fix log transport module isolation and add opt-
- #50566: feat: add Tavily web search provider extension
- #50562: Add native heartbeat interval config
- #50558: Add shell/exec payload type for cron jobs

## OTHER: 7
- #50590: Sandbox resolves skill SKILL.md to global path instead of sandbox-loca
- #50569: Ollama vision models (qwen3-vl, llama3.2-vision) not detected as suppo
- #50565: Tool call logs always tagged under feishu subsystem regardless of actu
- #50564: Skill descriptions have no size enforcement
- #50563: Message loss on gateway crash (ack-before-process)
