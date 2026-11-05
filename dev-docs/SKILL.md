---
name: dev-docs
description: "Use when starting a new project, creating a codebase or monorepo, updating project documentation, or documenting architecture and developer workflows."
---

# Developer Documentation

Create documentation that developers can inherit when joining and working on a
codebase. Documentation belongs to the project, not to a single task or chat.

## Required project documentation

Every new project or monorepo must have:

```text
README.md
docs/
├── README.md
├── 01-overview.md
├── 02-architecture.md
├── 03-project-structure.md
├── 04-development.md
└── 05-deployment.md
```

Add operational, security, testing, API, and troubleshooting guides when the
project needs them. Use the existing numbering and naming convention when the
repository already has one.

## Root README

Keep the root `README.md` as the project's entry point. It should explain:

- What the project does and the problem it solves
- The applications, packages, or services in the repository
- The technology stack and important external dependencies
- A visible **Getting Started** or **Quick Start** section with the exact
  startup steps for local development
- Prerequisites and environment setup
- Common development, test, lint, build, and deployment commands
- Links to the documentation index and the most important guides

## README startup section

The startup instructions must be in the root `README.md`, not only in
`docs/`. Follow the pattern used by the reference projects:

1. List prerequisites and required versions or services.
2. Show dependency installation from the correct directory.
3. Show how to create/configure environment variables, using `.env.example`
   without exposing secrets.
4. Show database generation, migrations, seeds, or other required preparation.
5. Show the exact command to start development.
6. State the local URL, health check, Swagger URL, or other useful confirmation
   that the application started successfully.
7. For monorepos, show both the root command and how to start each app or
   workspace independently when those paths differ.

Keep commands executable and consistent with the package scripts. Prefer a
short Quick Start for the common path and link to `docs/04-development.md` for
advanced setup, troubleshooting, and environment details.

## Documentation index

The root `docs/README.md` should describe the available guides and link to them.
At minimum, the documentation should cover:

- Project overview and system boundaries
- Architecture and major design decisions
- Project/module structure and naming conventions
- Development workflow and local setup
- Deployment and operational requirements

## Workflow

1. Inspect the repository, package manifests, source layout, existing README,
   and existing documentation before writing.
2. Preserve useful existing documentation and conventions; do not duplicate
   guides or create conflicting instructions.
3. Update the root `README.md` and the relevant `docs/` guide together when
   project behavior, architecture, setup, or scripts change.
4. Link documentation from the README and documentation index.
5. Prefer concise, task-oriented guidance with commands and examples that
   match the repository.
6. Remove stale instructions only when the replacement is documented clearly.

Do not create a documentation folder for a small, isolated code change unless
the user asks for documentation or the project does not yet have its required
documentation baseline.