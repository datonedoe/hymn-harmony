---
name: recall
description: Load saved project memory and context from previous sessions
user_invocable: true
---

# Recall Session Memory

Load and present the saved project memory from previous sessions.

## Instructions

1. Check if `.claude/memory/session.md` exists

2. If it exists:
   - Read the file contents
   - Present a clear summary to the user of:
     - When the last session was
     - What was accomplished
     - What the current state is
     - What next steps were identified
   - Ask if the user wants to continue from where they left off

3. If `.claude/memory/history.md` exists, mention that historical context is available

4. If no memory files exist:
   - Inform the user that no saved session memory was found
   - Suggest using `/save` at the end of sessions to preserve context

## Output Style

Be concise but informative. Format like:

---
**Last Session**: [date]

**What was done**: [brief summary]

**Current state**: [where things are]

**Suggested next steps**:
- [step 1]
- [step 2]

Ready to continue?

---
