---
name: screaming-architecture
description: "Use when designing, scaffolding, refactoring, or reviewing backend architecture. Apply the screaming-architecture convention: organize src/modules by business capability, keep shared cross-cutting code separate, and structure each module consistently."
---

# Screaming Architecture for Backend Modules

Default stack: NestJS + TypeScript. For Express or Fastify, keep the same
business-module boundaries and adapt module wiring to the framework's routing
and dependency-injection conventions.

## Core rule

Organize by business capability, not by technical layer. A newcomer should be
able to understand the product by looking at `src/modules/`.

Good:

```text
src/
├── modules/
│   ├── auth/
│   ├── users/
│   ├── orders/
│   └── shared/
│       ├── modules/ # Reusable framework/infrastructure modules
│       ├── guards/
│       ├── utils/
│       └── ...
```

Avoid top-level technical buckets such as `src/controllers/`,
`src/services/`, or `src/models/`.

## Standard module shape

Use this structure when creating or reorganizing a module. Only create folders
that the module actually needs.

```text
src/modules/<module>/
├── <module>.module.ts # Module wiring, when the framework uses modules
├── controllers/      # HTTP handlers; keep them thin
├── providers/        # Business/application operations
│   └── methods/       # One focused operation per .method.ts file
├── dto/               # Create, update, and other transport input shapes
├── enums/             # Enums owned by this module
├── schemas/           # Database schemas/models only when the ORM needs them
├── routes/            # Route registration, when the framework uses routes
├── integrations/      # External clients/adapters, when needed
└── <module>.spec.ts   # Tests, or a module-local tests/ folder
```

Keep related files inside their owning module. For example, user DTOs belong in
`users/dto`, user enums in `users/enums`, and user CRUD operations in
`users/providers/methods`.

Do not add a `queries/` folder by default. Put query logic in the owning
provider or method, unless the framework or an established project convention
requires a separate location.

### Provider method rules

- Keep each CRUD or use-case operation in its own file; do not combine all CRUD
  methods into one large provider file.
- Name split operation files with the `.method.ts` suffix, using business names
  such as `create-user.method.ts`, `find-users.method.ts`,
  `update-user.method.ts`, and `delete-user.method.ts`.
- Controllers translate transport input/output and delegate to providers.
- Providers contain business decisions and coordinate persistence or integrations.
- Do not put raw database queries or external HTTP calls in controllers.

### ORM and framework boundaries

Prefer the framework's established persistence convention when it gives the
module enough structure. For example, Prisma's generated client and schema are
the source of truth, so do not add a duplicate `schemas/` model layer merely to
match this tree.

Use `schemas/` for database models/schemas only when the selected framework or
ORM requires application-owned schema files. Do not invent abstraction layers
that duplicate framework-generated types.

## Shared code

Use `src/modules/shared/` for genuinely cross-module code only:

- `modules/` for reusable Nest/framework or infrastructure modules
- `utils/` for framework-independent reusable helpers
- `guards/` or authorization middleware used by multiple modules
- common validation, errors, constants, types, adapters, and infrastructure

Do not move module-specific logic into `shared/` for convenience. If only one
module uses it, keep it in that module. Shared code must not import private
implementation details from a feature module.

## Dependency rules

- Features communicate through a small public interface, not by reaching into
  another module's private folders.
- Dependencies should point toward business/application logic; infrastructure
 and framework adapters stay at the edge.
- Name modules, files, and symbols in the business language rather than generic
 technical terms.
- Keep tests next to the feature they cover.

## Reviewing an existing backend

Before proposing changes:

1. Inspect `src/modules/` and identify the existing module boundaries.
2. Inspect `src/modules/shared/` (or an existing equivalent such as `common/`)
   and separate truly shared code from misplaced feature code. Expect reusable
   framework modules under `src/modules/shared/modules/`.
3. Check representative modules, including auth, users, and a CRUD-heavy module.
4. Check the framework and ORM before requiring folders such as `schemas/`,
   `models/`, or `repositories/`.
5. Treat existing projects as references, not templates. Preserve established
   conventions where a migration is not part of the task.

## Deviations

Small scripts and tiny services may use a flatter structure. If an existing
project uses another structure, do not perform an incidental full migration:
describe the gap, preserve working behavior, and propose migration separately.
When deviating, state the framework or project constraint that requires it.

## Output requirements

When proposing or implementing a structure:

1. Show the folder tree first.
2. Give one sentence explaining why the tree reflects the business capabilities.
3. Identify what belongs in `src/modules/shared/`, including its
   `modules/` subfolder, and why it is truly cross-module.
4. Call out framework-driven exceptions, especially ORM-generated schemas.
5. Mention any existing-structure gaps that were intentionally left unmigrated.