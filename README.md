# BugFixer

An AI agent that automatically diagnoses and fixes bugs reported in GitLab issues.

## What it does

When a developer files a bug report and assigns BugFixer to the issue, the agent takes over completely. It reads the issue, maps the codebase, opens the buggy file, writes a fix with regression tests, creates a merge request, and posts a diagnosis comment back on the issue — all without any human involvement beyond that first assignment.

Nothing gets merged automatically. BugFixer always asks for human review before anything touches main.

## How to trigger it

1. Create a GitLab issue describing the bug in plain English
2. Assign **@ai-bugfixer-gitlab-ai-hackathon** to the issue
3. Watch Automate → Sessions as the agent works through the fix

That's it. BugFixer handles the rest.

## Tools used

- `get_issue` — reads the bug report
- `list_repository_tree` — maps the codebase
- `get_repository_file` — opens the buggy file
- `create_commit` — writes the fix and tests
- `create_merge_request` — opens an MR for human review
- `create_issue_note` — posts diagnosis back on the issue

## Built with

GitLab Duo Agent Platform, Claude (Anthropic), Python

## License

MIT — see LICENSE file