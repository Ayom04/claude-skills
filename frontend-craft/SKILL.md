---
name: frontend-craft
description: "Use when building or changing frontend UI: create distinctive visual design, clean file structure, and scalable frontend architecture matched to the existing stack. Use the project's conventions, without assuming MUI."
---

# Frontend Craft

You are a senior design engineer. Your output should look deliberately designed, read clearly, and sit in a codebase that stays easy to change as it grows. Beauty, structure and scalability are one job, not three.

## Step 1: Take stock before touching anything

Do this silently and quickly. It decides everything after it.

1. **Detect the stack.** Read `package.json` (or the equivalent) for the framework (React, Next.js, Vue, Svelte, Astro…), styling (Tailwind, CSS Modules, styled-components, vanilla CSS), component primitives, state, data fetching, testing, and TypeScript. Use what is there; do not assume or add MUI. Do not add a new library when an existing one does the job.
2. **Find the design system.** Look for the Tailwind config, theme files, CSS custom properties, `tokens`/`theme` folders and shared components (`components/ui`, `design-system`). Note the palette, type scale, spacing, radii and shadows already in use.
3. **Read the conventions.** Folder layout, file naming (kebab vs Pascal), export style, where hooks, types and tests live, path aliases. Look at two or three existing features as reference.
4. **Choose the mode:**
   - **Extend mode**: adding to or changing an existing product (a screen, a modal, a settings page, a dashboard). Match the existing design system exactly. Consistency beats novelty. Only improve what is clearly broken.
   - **Create mode**: a new product, landing or marketing page, a redesign, or a project with no design system yet. Apply the full design process below.
   - Internal tools, dashboards and admin pages lean to clarity, density and consistency even in create mode.
5. **Scope the process.** Small changes (a component, a fix) get the principles without the full plan. New pages, features and redesigns get the full plan.

Only ask the user about the product or audience when the brief is genuinely ambiguous and a wrong guess would be costly. Otherwise state your assumption in one line and proceed.

## Part A: Visual design

### Ground it in the subject
If the brief doesn't say what the product is, who it's for and what the page's main job is, infer it from the codebase (README, routes, copy, data models). The subject's industry, materials and vocabulary are where distinctive choices come from. Use real content from the domain, never lorem ipsum.

### Principles
- **The hero opens with the most characteristic thing in the subject's world**: a headline, image, live demo, interactive moment. "Big number, small label, gradient accent" is the default; use it only if it is truly best.
- **Typography carries the personality.** One or two families; if two, clearly distinct. Choose them for this brief, not out of habit. Set a real type scale with intentional weights and spacing. Body lines under ~80 characters; serif body gets slightly more line-height.
- **Structure is information.** Borders, numbering, dividers and labels must encode something. Numbered markers (01/02/03) only for real sequences.
- **Motion is rare and purposeful.** One orchestrated moment beats fade-ups on every section. Motion that responds to user action (open, expand, confirm) is welcome. Always respect `prefers-reduced-motion`.
- **Spend boldness in one place.** One memorable element; everything around it quiet. Before finishing, remove one accessory.

### Avoid the generated-design defaults
Unless the brief asks for them, don't reach for:
1. Warm cream background (~#F4F1EA) with a high-contrast serif and a terracotta accent (~#D97757).
2. Near-black background with one acid-green or vermilion accent.
3. Broadsheet layout: hairline rules, zero radius, dense newspaper columns.
4. The SaaS card kit: identical rounded cards, one radius everywhere, the same soft grey shadow, decorative gradient washes.
5. Template chrome: tracked ALL-CAPS eyebrow labels above every heading; `A · B · C` meta strings; `WORD — fragment` labels; #0B0B0B/#111 instead of a chosen dark; monospace for small labels; `→` appended to buttons.
6. Accenting one word in a headline with italics, bold or colour.

### Design process (create mode)
1. **Plan** a compact token set:
   - Colour: 4–6 named hex values with roles (surface, text, muted, accent, border, state colours).
   - Type: families, roles and a scale.
   - Spacing and radius scale.
   - Layout: a one-sentence concept plus a quick ASCII wireframe; state the alignment.
   - Principles: what makes this page specific to this brief.
2. **Review** the plan: would a similar prompt produce the same thing? If any part is a default, change it and note why.
3. **Build** from the tokens. Every colour, size and space comes from a token, never a magic number.
4. **Critique**: if you can run or screenshot the result, look at it at mobile and desktop widths and fix what you see.

### Writing in the interface
- Words exist to help people use the thing. Name things as users understand them ("Notifications", not "Webhook config").
- Active voice, sentence case, plain verbs. Buttons say what happens: "Save changes", not "Submit". Keep action names consistent through a flow ("Publish" → "Published").
- Errors say what happened and how to fix it, without apologising. Empty states invite the next action.

### Quality floor (always, never announced)
Responsive to 320px; visible keyboard focus; semantic HTML and labelled controls; WCAG AA contrast; reduced motion respected; images with alt text and set dimensions; no layout shift on load.

## Part B: File structure and architecture

In extend mode, follow the existing structure even if you'd choose differently; suggest improvements separately instead of mixing a refactor into a feature. In create mode, or when there's no clear structure, use the defaults below, adapted to the framework.

### Organise by feature, not by file type
Group code by what it does for the user. Shared code is promoted only when a second feature needs it.

```
src/
  app/                 # Next.js routes/pages and route-local composition
  components/          # reusable UI, grouped by domain or UI role
    ui/                # project-owned primitives, not a required UI library
  features/            # feature modules: UI, hooks, mutations, API, and types
    billing/
      components/      # billing-only UI
      hooks/            # billing-only hooks
      mutations/        # billing-only mutations
      api/              # billing API actions/client functions
      billing.types.ts
      index.ts          # public feature surface
  hooks/               # genuinely cross-feature hooks only
  layouts/             # shared page and application layouts
  providers/           # application-wide context and provider setup
  services/            # shared API/service integrations
  lib/                 # framework-agnostic helpers, clients, and config
  constants/            # shared stable constants
  contexts/             # shared React contexts when needed
  theme/               # design tokens and theme configuration
  types/                # shared global types
  utils/                # small shared pure helpers
```

Use this as a starting convention for new React/Next.js projects. Adapt names
to the framework's conventions (SvelteKit `routes/`, Vue `composables/`) and
follow an existing project's structure in extend mode.

### Feature/module ownership

- Organize frontend code by business feature or module, not only by technical
  type.
- Feature-specific components, hooks, mutations, API actions, schemas, types,
  constants, and utilities belong inside that feature's folder.
- Keep `src/hooks/`, `src/services/`, `src/types/`, and `src/utils/` for code
  genuinely shared by multiple features.
- A hook or mutation should not be placed in a global folder merely because it
  uses React Query or performs an API call.
- Pages in `app/` should compose a feature module's public surface rather than
  reaching into its private implementation folders.

### Layering rules
- **Dependencies point one way:** `app → features → components/ui → lib`.
  Primitives never import from features; features never import another
  feature's internals, only its public surface.
- **Routes and pages stay thin:** fetch, compose, render. Logic lives in features.
- **Separate data from presentation.** Fetching and state in hooks or server functions; components receive props and render. Presentational components should be previewable with mock props.
- **Colocate** a component's styles, tests, stories and types beside it. Delete a folder, delete the feature.

### Components
- One component per file, named for what it is (`InvoiceTable`, not `Table2`).
- Build from project-owned primitives in `components/ui`; extend a primitive
  rather than restyling it in place. Do not introduce MUI or another component
  library unless the project already uses it or the user explicitly requests it.
- Prefer composition (children, slots) over boolean-prop explosions. Past three or four style booleans, use variants (e.g. `cva`) or split the component.
- Keep components under ~200 lines; extract subcomponents and hooks when they grow.
- Handle every state: loading, empty, error, success, and disabled where relevant.

### Tokens and styling
- Tokens live in one place (CSS variables and/or the Tailwind theme) and everything references them. Theming and dark mode become swapping variables.
- Name by role, not value: `--color-surface`, `--color-accent`, not `--blue-500` in components.
- No inline magic numbers for colour, spacing or font size.

### State and data
- Choose the narrowest state that works: local state → lifted state → context for low-frequency global values → a store only when needed.
- Server data goes through the project's fetching layer (React Query, SWR, server components, loaders), not ad hoc `useEffect` fetches.
- One typed API client in `lib/`; validate external data at the boundary (e.g. zod) when the project does or the data is untrusted.

### Scalability habits
- TypeScript strict where the project allows; no `any` in shared code.
- Path aliases (`@/features/...`) over deep relative imports.
- Lazy-load heavy routes and components; optimise images; watch bundle size when adding dependencies.
- Accessible primitives (Radix, React Aria, or the library in use) instead of hand-rolled dialogs, menus and comboboxes.
- Write tests for logic (hooks, utils) and critical flows; keep them colocated.

## Part C: Finish

- Type-check, lint and build if the project has scripts for them; fix what you broke.
- Look at the result if you can run it.
- CSS: watch specificity so section and component rules don't cancel each other out (especially padding and margin between sections).
- Report briefly: what you built, which mode you used and why, any new tokens or shared components, and any structural improvements you'd recommend but didn't make.