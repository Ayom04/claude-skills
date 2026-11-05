---
name: codebase-onboarding
description: Use when I'm new to a codebase with little or no documentation and need to fully understand what it does, how it's structured, and how to work in it.
---

# Codebase Onboarding

Build a thorough, accurate understanding of this codebase. Read as many files as you need.

## Safety rules
- Read-only. Do not edit, create, or delete files unless I ask.
- Do not install dependencies, run the app, or run scripts unless I approve.
- Do not print the contents of `.env` files, keys, or credentials. If you find secrets in the repo, report the file name only.

## Steps
1. **Identify:** language(s), framework(s), package manager, monorepo or not, database/ORM, major libraries.
2. **Entry points:** where the app starts, where routes/handlers/jobs are registered.
3. **Structure:** every main module or folder, what it is responsible for, and how they depend on each other.
4. **Data:** models/schemas, relationships, migrations, and how data is stored and accessed.
5. **Flows:** trace the key flows end to end (for example auth, the main business operations, background jobs), from entry to database and back.
6. **Integrations:** external APIs, queues, caches, email, storage, third-party services.
7. **Config and environment:** environment variable names (not values), config files, feature flags, different environments.
8. **Infra:** Docker, CI/CD, deployment setup, scripts.
9. **Testing:** test setup, coverage, how to run tests.
10. **History:** recent git log, what changes most, and who or what is active.
11. **Quality and risks:** dead code, duplication, security concerns, missing tests, fragile or unclear areas, technical debt.

## Output
Give a full, well-organized report:
- Overview: what the system does and for whom
- Tech stack
- Architecture and folder structure, with a tree
- Module-by-module breakdown
- Data model
- Key flows, step by step
- Integrations and infrastructure
- How to set up, run, and test (commands found in the repo)
- Risks, gaps, and unclear areas
- Suggested next things to explore

Use file paths as references. Mark anything inferred as "likely" and anything confirmed from a file as confirmed. Never invent what you did not read. If something is unclear, say so and say what you would check next.

## Documentation
Do not create docs files unless I ask. If I ask, write them under `docs/`.