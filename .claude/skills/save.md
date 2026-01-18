---
name: save
description: Save current session context and progress to project memory
user_invocable: true
---

# Save Session Memory

Save a summary of the current session to the project's local memory.

## Instructions

1. Create the memory directory if it doesn't exist: `.claude/memory/`

2. Generate a session summary that includes:
   - **Date**: Current date/time
   - **Summary**: Brief overview of what was accomplished this session
   - **Files Modified**: List of files that were created, edited, or deleted
   - **Key Decisions**: Important decisions or approaches taken
   - **Current State**: Where things stand now
   - **Next Steps**: What should be done next (if any)
   - **Open Questions**: Any unresolved issues or questions

3. Save to `.claude/memory/session.md` (overwrites previous)

4. Optionally append a timestamped entry to `.claude/memory/history.md` for historical reference

5. Confirm to the user what was saved

## Output Format

The session.md file should be structured like:

```markdown
# Project Session Memory

**Last Updated**: [timestamp]

## Summary
[What was accomplished]

## Files Modified
- [file1]: [what changed]
- [file2]: [what changed]

## Key Decisions
- [decision 1]
- [decision 2]

## Current State
[Where the project stands]

## Next Steps
- [ ] [task 1]
- [ ] [task 2]

## Open Questions
- [question 1]
```
