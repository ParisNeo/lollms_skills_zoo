---
name: incident-response-playbook
description: Systematic approach to detecting, responding to, and learning from production incidents. Use during active incidents, when building on-call processes, or conducting post-mortems.
---

# Incident Response Playbook

A battle-tested framework for handling production incidents with speed, clarity, and continuous improvement.

## Incident Severity Classification

| Level | Name | Response Time | Examples |
|-------|------|---------------|----------|
| SEV1 | Critical | Immediate | Complete outage, data loss, security breach |
| SEV2 | Major | < 15 min | Significant degradation, partial outage |
| SEV3 | Minor | < 1 hour | Limited impact, workaround available |
| SEV4 | Low | Next business day | Cosmetic issues, minor bugs |

## The Incident Command System

### Roles

**Incident Commander (IC)**
- Owns the incident end-to-end
- Makes final decisions
- Coordinates all responders
- Communicates with stakeholders

**Technical Lead**
- Directs technical investigation
- Delegates debugging tasks
- Evaluates proposed fixes

**Communications Lead**
- Updates status page
- Notifies affected customers
- Drafts internal/external communications

**Scribe**
- Documents timeline
- Records decisions and actions
- Prepares post-mortem draft

### Escalation Path

```
On-call Engineer → Team Lead → Engineering Manager → VP Engineering → CTO
     (0 min)         (15 min)      (30 min)            (60 min)      (SEV1)
```

## Response Phases

### Phase 1: Detection & Triage (0-5 minutes)

**Immediate Actions:**
1. Acknowledge the alert
2. Declare incident severity
3. Assemble response team
4. Open incident channel (Slack/Teams)
5. Start incident document

**Triage Questions:**
- What is the user impact?
- When did it start?
- What changed recently?
- Is it getting worse?

### Phase 2: Investigation (5-30 minutes)

**Debugging Checklist:**
- [ ] Check recent deployments
- [ ] Review monitoring dashboards
- [ ] Examine error logs
- [ ] Verify infrastructure health
- [ ] Test external dependencies
- [ ] Check resource utilization

**Parallel Investigation Tracks:**
- Track A: Recent changes (deploys, config, feature flags)
- Track B: Infrastructure (servers, network, databases)
- Track C: External factors (traffic spike, dependency failure)

### Phase 3: Mitigation (varies)

**Mitigation Options (in order of preference):**
1. **Rollback** - Revert to last known good state
2. **Feature flag** - Disable problematic feature
3. **Scale** - Add resources to handle load
4. **Failover** - Switch to backup systems
5. **Hotfix** - Deploy targeted fix

**Decision Framework:**
```
Can we rollback? → Yes → Rollback
       ↓ No
Can we disable the feature? → Yes → Disable
       ↓ No
Can we scale/failover? → Yes → Scale/Failover
       ↓ No
Deploy hotfix with extra review
```

### Phase 4: Resolution & Verification

**Resolution Criteria:**
- [ ] User impact eliminated
- [ ] Monitoring shows normal levels
- [ ] Root cause identified (or mitigation confirmed)
- [ ] Fix verified in production

**Verification Steps:**
1. Monitor for 15-30 minutes post-fix
2. Run synthetic checks
3. Verify with affected users if possible
4. Check for secondary effects

### Phase 5: Communication

**Status Page Updates:**
- Investigating: "We're aware of an issue affecting X"
- Identified: "We've identified the cause and are working on a fix"
- Monitoring: "A fix is deployed and we're monitoring"
- Resolved: "The issue is resolved. We'll publish a post-mortem."

**Internal Updates:**
- Every 30 minutes during active incident
- Include: current status, next steps, ETA if known

## Communication Templates

### Initial Declaration
```
🚨 SEV2 INCIDENT DECLARED 🚨
Impact: API response times degraded (p99 > 5s)
Started: 2025-01-15 14:32 UTC
IC: @alice
Channel: #incident-2025-01-15-api-latency
Doc: [link]
```

### Status Update
```
📊 UPDATE [14:47 UTC]
Status: Identified
Cause: Database connection pool exhaustion
Action: Scaling pool size, ETA 10 min
Next update: 15:00 UTC
```

### Resolution
```
✅ RESOLVED [15:23 UTC]
Duration: 51 minutes
Impact: API latency degraded for 23% of requests
Resolution: Increased connection pool, deployed fix
Post-mortem: Scheduled for tomorrow
```

## Post-Incident Process

### Blameless Post-Mortem

**Timeline Reconstruction:**
- What happened, when?
- What did we know, when?
- What actions were taken?

**Root Cause Analysis:**
- Use "5 Whys" technique
- Identify contributing factors
- Distinguish trigger from underlying cause

**Action Items:**
| Action | Owner | Deadline | Priority |
|--------|-------|----------|----------|
| Add connection pool monitoring | @bob | 2025-01-22 | High |
| Document pool sizing runbook | @carol | 2025-01-29 | Medium |
| Implement circuit breaker | @dave | 2025-02-05 | Medium |

### Post-Mortem Template

```markdown
# Post-Mortem: [Incident Title]

## Summary
One paragraph: what happened, impact, resolution.

## Impact
- Duration: X minutes
- Users affected: Y
- Revenue impact: $Z (if applicable)

## Timeline
| Time | Event |
|------|-------|
| 14:32 | Alert fired |
| 14:35 | IC assigned |
| ... | ... |

## Root Cause
Technical explanation of what went wrong.

## Contributing Factors
- Factor 1
- Factor 2

## What Went Well
- Quick detection
- Effective communication

## What Went Poorly
- Delayed escalation
- Missing runbook

## Action Items
[Table from above]

## Lessons Learned
Key takeaways for the organization.
```

## Prevention Strategies

### Monitoring & Alerting
- **Golden signals**: Latency, traffic, errors, saturation
- **SLO-based alerts**: Alert on error budget burn rate
- **Synthetic monitoring**: Proactive user journey testing

### Resilience Patterns
- **Circuit breakers**: Fail fast when dependencies fail
- **Bulkheads**: Isolate failure domains
- **Graceful degradation**: Core features work when extras fail
- **Retry with backoff**: Handle transient failures

### Operational Readiness
- **Runbooks**: Step-by-step for common issues
- **Game days**: Practice incident response
- **Chaos engineering**: Proactively find weaknesses
- **On-call training**: Prepare responders

## On-Call Best Practices

### Handoff Checklist
- [ ] Review open incidents
- [ ] Check recent deployments
- [ ] Verify monitoring is healthy
- [ ] Update contact information
- [ ] Test alerting (page yourself)

### During Your Shift
- Keep laptop charged and nearby
- Set up notification escalation
- Know your escalation path
- Don't hesitate to escalate early

### Self-Care
- Take breaks after incidents
- Hand off if you're overwhelmed
- Debrief with team after tough shifts
- Advocate for sustainable on-call load

## Tools & Integrations

| Category | Tools |
|----------|-------|
| Alerting | PagerDuty, Opsgenie, VictorOps |
| Status Page | Statuspage.io, Cachet, Instatus |
| Incident Management | Incident.io, FireHydrant, Rootly |
| Communication | Slack, Teams, Zoom |
| Documentation | Notion, Confluence, Google Docs |

## Metrics to Track

- **MTTD**: Mean Time To Detect
- **MTTR**: Mean Time To Resolve
- **MTBF**: Mean Time Between Failures
- **Incident count by severity**
- **Action item completion rate**
- **Post-mortem completion rate**

## Anti-Patterns to Avoid

❌ **Hero culture**: One person always saves the day
✅ **Team response**: Distributed knowledge and responsibility

❌ **Blame culture**: Finding who to punish
✅ **Blameless culture**: Finding what to improve

❌ **Silent incidents**: Fixing without telling anyone
✅ **Transparent incidents**: Communicate early and often

❌ **Skipping post-mortems**: "Too busy" to learn
✅ **Mandatory post-mortems**: Every SEV1/SEV2 gets one