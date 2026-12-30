## GitHub Repo Cleanup - Dedupe & Organize

### Audit Required
- Identify duplicate directory names across repos
- Map canonical layout for each project
- List files to dedupe (preserving history)
- Update imports/paths/docs after restructure

### Safety Constraints
- No deletion of unique content
- No safety guard changes
- Verify CI passes after each change
- Preserve git history during moves

### Next Steps
1. Run `find . -type d | sort | uniq -d` to find duplicate dirs
2. Propose canonical structure per project
3. Execute moves with `git mv` to preserve history
4. Update all references and verify CI green
