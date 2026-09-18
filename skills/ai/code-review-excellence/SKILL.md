---
name: code-review-excellence
description: Systematic methodology for conducting thorough, constructive code reviews that improve code quality, catch bugs early, and mentor developers. Use when reviewing pull requests, conducting code audits, or establishing review standards for a team.
---

# Code Review Excellence

A comprehensive framework for conducting effective code reviews that balance thoroughness with respect for the author's work.

## Core Principles

1. **Review the code, not the author** - Focus on the work, maintain psychological safety
2. **Seek to understand before judging** - Ask questions when intent is unclear
3. **Prioritize impact** - Distinguish between blockers, suggestions, and nitpicks
4. **Teach through feedback** - Explain the "why" behind every comment

## Review Checklist Framework

### 1. Correctness (Blockers)
- [ ] Logic errors and edge cases
- [ ] Off-by-one errors and boundary conditions
- [ ] Null/undefined handling
- [ ] Race conditions and concurrency issues
- [ ] Security vulnerabilities (injection, XSS, CSRF, etc.)
- [ ] Resource leaks (unclosed connections, memory leaks)

### 2. Architecture & Design
- [ ] Single Responsibility Principle adherence
- [ ] Proper abstraction levels
- [ ] Dependency management and coupling
- [ ] API design consistency
- [ ] Error handling strategy
- [ ] State management approach

### 3. Code Quality
- [ ] Naming clarity and consistency
- [ ] Function/method length and complexity
- [ ] Code duplication (DRY principle)
- [ ] Magic numbers and hardcoded values
- [ ] Comment quality (why, not what)
- [ ] Dead code removal

### 4. Performance
- [ ] Algorithmic efficiency (time/space complexity)
- [ ] Database query optimization (N+1 problems)
- [ ] Caching opportunities
- [ ] Unnecessary computations in loops
- [ ] Memory allocation patterns

### 5. Testing
- [ ] Test coverage adequacy
- [ ] Edge case testing
- [ ] Test readability and maintainability
- [ ] Mock/stub appropriateness
- [ ] Integration vs unit test balance

### 6. Documentation
- [ ] API documentation completeness
- [ ] Complex logic explanation
- [ ] README updates for user-facing changes
- [ ] Changelog entries where applicable

## Comment Classification System

| Prefix | Meaning | Required Action |
|--------|---------|-----------------|
| `[BLOCKER]` | Must fix before merge | Author must address |
| `[SUGGESTION]` | Improvement opportunity | Author should consider |
| `[QUESTION]` | Seeking clarification | Author must respond |
| `[NITPICK]` | Minor style preference | Optional to address |
| `[PRAISE]` | Positive reinforcement | None (but appreciated!) |
| `[SECURITY]` | Security concern | Immediate attention required |

## Effective Comment Patterns

### Instead of: "This is wrong"
```
[BLOCKER] This condition will always evaluate to true because `x` is 
assigned rather than compared. Did you mean `x === value`?
```

### Instead of: "Bad variable name"
```
[SUGGESTION] Consider renaming `data` to `userPermissions` to clarify 
what this collection contains. This will help future readers understand 
the authorization flow without tracing back to the source.
```

### Instead of: "Why did you do this?"
```
[QUESTION] I'm not familiar with this pattern. Could you explain why 
we're using a callback here instead of async/await? I want to make sure 
I understand the tradeoffs before approving.
```

## Review Process Workflow

### Phase 1: Context Gathering (5-10 minutes)
1. Read the PR description and linked issues
2. Understand the business/problem context
3. Skim the entire diff to gauge scope
4. Check CI/CD status and test results

### Phase 2: Deep Review (time varies)
1. Start with the most critical files (core logic, security-sensitive)
2. Trace data flow through the changes
3. Verify error handling paths
4. Check for unintended side effects
5. Review tests for adequacy

### Phase 3: Feedback Composition
1. Draft all comments before submitting
2. Order by priority (blockers first)
3. Group related comments
4. Include positive observations
5. Write a summary comment with overall assessment

### Phase 4: Follow-up
1. Respond to author questions promptly
2. Re-review after changes
3. Approve when satisfied, or escalate if blocked
4. Document any deferred items as follow-up tickets

## Common Anti-Patterns to Flag

### The "God Object"
```python
# Flag this pattern
class UserManager:
    def create_user(self): ...
    def send_email(self): ...
    def generate_report(self): ...
    def process_payment(self): ...
    def audit_log(self): ...
```

### The "Shotgun Surgery"
When a single change requires modifying many files, suggesting poor encapsulation.

### The "Copy-Paste Programming"
Duplicated code blocks with minor variations - extract to shared functions.

### The "Magic String/Number"
```javascript
// Flag this
if (status === 3) { ... }

// Suggest this
const STATUS_APPROVED = 3;
if (status === STATUS_APPROVED) { ... }
```

## Team Calibration Exercises

1. **Review the same code independently**, then compare notes
2. **Retro on past reviews** - what was missed? What was over-flagged?
3. **Pair reviewing** for complex or high-risk changes
4. **Rotate review assignments** to spread knowledge

## Metrics for Healthy Review Culture

- Time to first review: < 24 hours
- Review iteration count: 1-3 rounds typical
- Comment resolution rate: > 90% before merge
- Post-merge defect rate: trending downward
- Author satisfaction: surveyed regularly

## Tools Integration

- **GitHub/GitLab**: Use suggestion blocks for one-click fixes
- **CodeScene/CodeClimate**: Automated complexity and duplication detection
- **SonarQube**: Security and reliability scanning
- **Custom linters**: Enforce team-specific conventions automatically

## Escalation Paths

When reviewers disagree:
1. Discuss in PR comments (async)
2. Move to video call if unresolved (sync)
3. Involve a third reviewer or tech lead
4. Document decision rationale for future reference

Remember: The goal is not perfect code, but **better code** and **shared understanding**.