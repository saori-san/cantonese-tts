# Deep Analysis: gh-issues Skill Architecture

## What Problem Does It Solve?
Manual GitHub issue fixing is sequential, error-prone, and requires constant human context-switching. This skill automates:
- Issue triage and filtering
- Branch management
- Code analysis and fixing
- PR creation
- Review comment handling
**AT SCALE** with parallel sub-agents.

## How It Works (6-Phase Architecture)

### Phase 1: Parse Arguments
- Handles flags like `--watch`, `--cron`, `--fork`, `--reviews-only`
- Supports both interactive and daemon modes
- Fork mode allows working from your own fork

### Phase 2: Fetch Issues
- Uses GitHub Issues API (REST, not gh CLI)
- Filters out PRs from issues response
- Handles milestone/assignee resolution
- Authentication via GH_TOKEN env

### Phase 3: Present & Confirm
- Shows issues in table format
- Supports dry-run mode
- If `--yes`: auto-processes all issues
- Records BASE_BRANCH from git HEAD

### Phase 4: Pre-flight Checks
This is critical for preventing conflicts:
1. **Dirty working tree check** - warns if uncommitted changes
2. **Records base branch** - where branches will be created from
3. **Verifies remote access** - fork or origin reachable
4. **Token validation** - GH_TOKEN works
5. **PR existence check** - skips if PR already open for issue
6. **Branch existence check** - skips if branch exists on push repo
7. **Claims-based tracking** - uses `/data/.clawdbot/gh-issues-claims.json` with 2h expiry to prevent duplicate processing during cron runs

### Phase 5: Spawn Sub-agents (Parallel)
**Normal mode:** Spawns up to 8 concurrent sub-agents to fix issues
**Cron mode:** Sequential cursor-based processing, fire-and-forget

Each sub-agent receives a detailed prompt covering:
- Confidence check (1-10) before fixing
- Branch creation from base
- Code analysis via grep/find
- Minimal focused fix
- Testing
- Commit with conventional message
- Push to remote with token auth
- PR creation via GitHub API
- Optional Telegram notification

**Smart constraints:**
- No force-push
- No unrelated changes
- 60-minute timeout per issue
- Report on failures, not just success

### Phase 6: PR Review Handler
**The most sophisticated part** - monitors PRs for review comments:

**6.1 Discover PRs**: Can target PRs from Phase 5 or scan for existing `fix/issue-*` PRs

**6.2 Fetch Reviews from 4 sources:**
- PR reviews (top-level)
- PR review comments (inline/file-level)
- PR issue comments (general thread)
- PR body for embedded reviews (Greptile markers)

**6.3 Analyze Actionability**:
**NOT actionable:** LGTM, approvals, informational bot comments
**IS actionable:** CHANGES_REQUESTED, specific code requests like "this test needs updating", "please fix", inline comments about bugs

**6.4-6.6**: Spawns review-fix sub-agents to address comments

**6.7 Watch Mode**: Loops with interval, accumulates PROCESSED_ISSUES and ADDRESSED_COMMENTS

## Why It Works

### External State Management
- Claims file with TTL prevents duplicate work
- Cursor file tracks sequential progress in cron mode
- No reliance on git state between runs

### Clear Separation of Concerns
- Orchestrator = coordinator (makes no code changes)
- Sub-agents = implementers (fix one issue each)
- Each has distinct responsibilities and failure modes

### Defensive Design
- Pre-flight checks catch problems early
- Confidence scoring prevents low-quality fixes
- Multiple authentication fallbacks
- Atomic operations: one issue → one branch → one PR

### Parallelism Without Chaos
- Claims system prevents race conditions
- Different branches per issue = no merge conflicts between agents
- Single PR per issue = easy to track and review

## Key Pattern: Fire-and-Forget Sub-agents
The orchestrator spawns agents and doesn't wait. Watch mode handles coordination. Cron mode uses cursor tracking. This is "eventual consistency" - the system doesn't block on slow agents.

## Could Apply To:
- Jira ticket processing
- Code review request handling
- Documentation updates across repos
- Security patch automation

---
Analysis depth: Full SKILL.md read (2000+ lines)
Model: kimi (nvidia-nim/moonshotai/kimi-k2.5)
Time: 2026-03-13T15:27:00Z
