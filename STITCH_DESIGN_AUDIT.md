# Stitch Design Audit: MyLearning

## Audit scope and status

This audit covers the exported source in `design/` and the design-system specification in `mylearning_design_system.md`. It does not include application implementation or source changes.

The request referred to a `stitch-design` folder, but no such folder exists in the project root. The actual export is in `design/`. It contains 14 self-contained HTML screen exports, one local PNG asset set per relevant screen, and full-page PNG previews. No JavaScript framework, React source, package manifest, build configuration, component library source, or CSS source file is present.

## Project structure

```text
stitch_mylearning_educational_saas_platform/
|-- mylearning_design_system.md
`-- design/
    |-- academic_programmes/
    |   |-- code.html
    |   |-- screen.png
    |   `-- images/
    |-- assignment_project/
    |-- course_catalogue/
    |-- course_overview/
    |-- dashboard/
    |-- general_settings/
    |-- learning_pathways/
    |-- lesson_player/
    |-- pathway_detail/
    |-- programme_detail/
    |-- programme_structure_editor/
    |-- progress_analytics/
    |-- quiz_interface/
    `-- resource_library/
```

Each screen folder follows the same export pattern:

- `code.html`: complete document with Tailwind CDN configuration, markup, and small inline JavaScript.
- `screen.png`: a rendered 1280px-wide preview of the page.
- `images/`: user/avatar and illustrative/course artwork used by that page.

There are 14 HTML files and 34 PNG files. Screen heights vary from 1024px to 1361px, and the catalogue and dashboard previews are taller than the fixed 1024px minimum used in the markup.

## Technology stack

### Frontend framework

- No compiled frontend framework or component framework is present.
- The export is static HTML.
- Tailwind CSS is loaded from `https://cdn.tailwindcss.com?plugins=forms,container-queries`.
- Tailwind configuration is embedded in every `code.html` file through `globalThis.tailwind.config`.
- Interactions are implemented with browser-native inline JavaScript and DOM class manipulation.
- Google Fonts supplies Red Hat Display, Commissioner, and Red Hat Mono.
- Google Material Symbols supplies icons through the `material-symbols-outlined` font.

There is no evidence of React, Next.js, Vite, Vue, Angular, Svelte, TypeScript, Node dependencies, or a CSS build pipeline.

### Runtime dependencies

The HTML relies on four external CDN/resource families:

1. Tailwind CDN and the forms/container-queries plugins.
2. Google Fonts API for all three type families.
3. Material Symbols Outlined font.
4. PNG files stored locally under each screen's `images/` directory.

The CDN Tailwind runtime is suitable for prototype viewing but not for a production build. It will download and compile CSS in the browser, has no pinned Tailwind package version, and is unavailable/offline if network access is blocked.

## Available screens

| Export folder | Page title | Main purpose |
|---|---|---|
| `academic_programmes` | Academic programmes | Listing and filtering academic programmes |
| `assignment_project` | Assignment & Project | Assignment brief, submission details, and submission interaction |
| `course_catalogue` | Course catalogue | Search and filter reusable courses |
| `course_overview` | Course overview | Course details, curriculum, progress, and related assessments |
| `dashboard` | Dashboard | Personal learning summary and continuation links |
| `general_settings` | General settings | Profile/preferences form shell |
| `learning_pathways` | Learning pathways | Listing learning pathways |
| `lesson_player` | Lesson player | Video/reading lesson, notes, completion, and curriculum |
| `pathway_detail` | Frontend Developer | Detail view for a goal-oriented learning pathway |
| `programme_detail` | BSc Computer Science | Detail view for an academic programme hierarchy |
| `programme_structure_editor` | Programme structure editor | Hierarchy builder and unit inspector |
| `progress_analytics` | Progress & analytics | Learning metrics, charts, and progress summaries |
| `quiz_interface` | Quiz interface | Quiz attempt and results views |
| `resource_library` | Resource library | Searchable resource catalogue |

The principal content flow is:

```text
Dashboard
  |-- My Learning / Lesson Player
  |-- Course Catalogue
  |     `-- Course Overview
  |           |-- Lesson Player
  |           |-- Quiz Interface
  |           `-- Assignment / Project
  |-- Learning Pathways
  |     `-- Pathway Detail
  |           `-- Course Overview
  |-- Academic Programmes
  |     |-- Programme Detail
  |     `-- Programme Structure Editor
  |-- Resource Library
  |-- Progress & Analytics
  `-- General Settings
```

## Screen organisation and navigation

Every page contains a repeated application shell:

- A 64px sticky top bar.
- A 256px desktop sidebar, or a 72px collapsed sidebar on the lesson player.
- A fixed mobile slide-over sidebar below `lg`.
- A breadcrumb area.
- A global search field on medium and larger viewports.
- A notification icon.
- A profile/avatar link.
- Main page content in a `1200px` maximum-width container.

The sidebar active state is represented visually in markup. The desktop collapse control and mobile backdrop control are handled by inline JavaScript:

- `toggleSidebarCollapse()`
- `toggleMobileSidebar()`

Other visible interactions include:

- `filterCourses()` for catalogue search/category/difficulty filtering.
- `toggleSection()` for course overview curriculum sections.
- `switchLessonMode()` for video/reading lesson modes.
- `toggleComplete()` for lesson completion state.
- `toggleCurriculum()` for curriculum accordions.
- `toggleQuizView()` between quiz attempt and results.
- `toggleTree()` for programme hierarchy expansion.
- `addTopUnit()` for inserting a DOM-only new hierarchy unit.
- `submitAssignment()` for assignment submission feedback.

Most controls are decorative or demonstrative; they do not persist data or call an API.

## Reusable components

Although no component files or components directory is present in the export, the design system document names six component families and the HTML repeatedly marks canonical variants with `data-component-*` attributes.

### Navigation and shell

- App sidebar
- Collapsible sidebar
- Mobile sidebar backdrop/drawer
- Top bar
- Breadcrumb
- Global search
- Notification button
- User profile summary

### Buttons

- Primary button
- Secondary/bordered button
- Icon button
- Button with icon
- Text action
- Destructive action

### Cards and panels

- Elevated card
- Action card
- Interactive card variants
- Metric/stat card
- Feature/banner card
- Nested hierarchy panel
- Lesson notes panel

### Content controls

- Text/input fields
- Search field
- Textarea
- Select
- Checkbox/radio-style choices
- Tabs and segmented controls
- Accordions
- Curriculum/tree rows

### Information components

- Numeric/dot badge
- Status pill
- Progress bar
- Avatar
- Table
- Tabular metrics
- Breadcrumb
- Empty/action states

The design system markdown explicitly claims a `components/` sticker sheet, but that directory is absent. The component names and variants therefore exist only as repeated markup and `data-component-*` annotations, not as reusable implementation files.

## Design system

### Visual direction

The design is a light-first “Academic Modern SaaS” system: high-clarity white surfaces, cool neutral backgrounds, dark navy text, royal-blue primary actions, and small semantic success/warning/error accents.

### Core palette

- Primary: `#0037B0`
- Primary container: `#1D4ED8`
- Primary tint: `#EFF4FF`
- Navy text/on-background: `#0B1C30`
- Background: `#F8FAFC`
- Surface: `#FFFFFF`
- Surface container: `#F1F5F9`
- Secondary text: `#475569`
- Borders: `#CBD5E1` / `#E2E8F0`
- Success: `#006A61`
- Warning: `#904D00`
- Error: `#BA1A1A`

The Tailwind config in each HTML file repeats this palette and is the source of truth visible in the export.

### Typography

- Headings: Red Hat Display
- UI and body: Commissioner
- Code and tabular metrics: Red Hat Mono
- Numeric values use `tabular-nums`.
- Headings are bold and tightly tracked.
- Body copy is 14px/22px or 16px/26px.
- The mobile display heading is 28px/36px; desktop display is 36px/44px.

### Shape and depth

- Small: `6px`
- Default: `8px`
- Medium: `12px`
- Large: `16px`
- Extra large: `24px`
- Pill/full: `9999px`

Elevation is intentionally restrained: mostly tonal surfaces and 1px borders. Shadows are reserved for hover states, menus, or elevated overlays.

### Spacing

The exported classes use a 4px/8px spacing system:

- 4px extra small
- 8px small
- 16px medium
- 24px large
- 32px extra large
- 40px section spacing
- 24px page margin

Desktop content is generally capped at 1200px; dashboard and listing sections use 16–24px page padding.

### Layout and responsive behaviour

- Desktop: persistent 256px sidebar.
- Large tablet/desktop: `lg` breakpoint switches the sidebar to desktop sticky positioning.
- Mobile: fixed slide-over drawer, triggered by the top-bar menu button.
- Search collapses below `md`.
- Profile text collapses below `sm`.
- Grids generally move from 1 column to 2 columns at `md` and 3 columns at `lg`.
- Lesson player uses an 8/4 column split at `xl`.
- Programme editor uses a 7/5 column split at `lg`.
- Course catalogue uses 1/2/3-card grids.
- The lesson player deliberately starts collapsed to 72px on desktop.

### Motion

- State changes: 120ms, ease-out.
- Surface enter: 200ms, custom cubic-bezier easing.
- Surface exit: 150ms, custom cubic-bezier easing.

The interactions are conservative and avoid looping or bouncing animation.

## Dependencies

### Present dependencies

| Dependency | Usage |
|---|---|
| Tailwind CDN | All layout and visual styling |
| Tailwind Forms plugin | Form control normalization |
| Tailwind Container Queries plugin | Registered but not visibly used |
| Red Hat Display | Headings and display text |
| Commissioner | Body copy and controls |
| Red Hat Mono | Code, credits, and metrics |
| Material Symbols Outlined | Iconography |
| Browser DOM APIs | Inline interactions |

### Manifest or package dependencies

None. There is no `package.json`, lockfile, import map, TypeScript config, bundler config, test setup, or lint configuration.

## Potential technical issues

### Export structure and routing

1. The HTML routes refer to sibling directories with names such as `../dashboard/Dashboard.html`, `../course-catalogue/CourseCatalogue.html`, and `../programme-editor/ProgrammeStructureEditor.html`.
2. The export's real folders use snake_case names such as `dashboard/`, `course_catalogue/`, and `programme_structure_editor/`, and files are always `code.html`.
3. If served as-is, navigation links will resolve to paths that do not exist. The route names need a routing adapter or renamed folder structure.

### Static-Tailwind issues

1. Tailwind is loaded from a CDN, so the application is not production-buildable until Tailwind is pinned and bundled.
2. Every page repeats a large Tailwind configuration block. It would need to be centralized.
3. Arbitrary Tailwind classes and dynamic DOM class changes depend on the CDN runtime.
4. Google Fonts and Material Symbols require network access and can cause layout shifts or missing icons offline.
5. The Tailwind CDN emits runtime warnings in production and is not an appropriate final dependency.

### No reusable implementation

1. There are no React/Vue components or shared template partials.
2. Sidebar, top bar, font setup, colors, and Tailwind config are copied across every page.
3. `data-component-*` annotations do not generate components or guarantee visual implementation consistency.
4. The referenced `components/` directory mentioned in the design system is absent.

### Interaction and data issues

1. Course filtering is client-only and has no empty state or reset behavior described in the export.
2. Assignment submission uses a DOM alert or status simulation rather than upload/API behavior.
3. Lesson completion, notes, curriculum state, quiz answers/results, hierarchy edits, settings, and search state are not persisted.
4. Video and audio controls are static artwork/labels; no real media player is implemented.
5. Placeholder links such as `href="#"` do not represent real lesson routes.
6. There is no authentication, authorization, API contract, loading state, error state, or role/permission model.
7. The structure editor does not implement drag-and-drop, renaming, child creation, saving, or backend updates despite visual affordances.

### Accessibility issues

1. Some icon-only controls have accessible labels, but not every visual control is labelled consistently.
2. Some interactions are implemented only with inline `onclick`; keyboard semantics may be incomplete for custom controls.
3. Focus management for the slide-over sidebar, modal-like surfaces, dropdowns, and dynamic panels is not implemented.
4. Canvas-like progress/charts are shown as static markup and may lack textual alternatives.
5. Heading structure should be audited in a componentized implementation because repeated h1 usage and visual hierarchy are not uniform across screens.

### Responsive and visual risks

1. Several screen previews are taller than the page viewport and the markup uses fixed `min-h-[1024px]` in some places.
2. Desktop sticky positioning and fixed mobile sidebars need real viewport-height testing.
3. Asset names vary and can be duplicated or disconnected from content.
4. External fonts can render differently if unavailable.
5. The export has no dark-mode implementation despite `darkMode: 'class'` being enabled.

### Route and asset maintenance

1. The HTML has no index/landing page or shared router.
2. Avatar images are duplicated in every screen's `images/image_1.png`.
3. There are no image dimensions or modern image formats declared.
4. The export contains no robots, favicon, metadata, sitemap, SEO configuration, or deployment configuration.

## Missing pages or incomplete functionality

The following areas are not represented by complete screens:

- Authentication and account onboarding.
- Password reset and sign-out flows.
- Full notification list/dropdown.
- Search results page.
- A dedicated “My Learning” listing separate from the lesson player.
- Full help/support content.
- Accessibility settings.
- Assessment submission upload/API.
- Real quiz question state and answer validation.
- Student/teacher/admin role separation.
- Course and pathway creation/edit screens.
- Real drag-and-drop hierarchy editing.
- Saved notification/preferences and profile management behavior.
- API loading, validation, permissions, and error states.

The design system markdown also refers to component sticker sheets that are not exported.

## Direct-use assessment

The exported code can be used as **visual and interaction reference**, but it should not be deployed directly as a finished application.

Reasons:

- No production framework or build system.
- Broken/inconsistent route paths.
- Repeated configuration and shell markup.
- CDN-only styling and fonts.
- Placeholder assets and static PNG-derived content.
- DOM-only interactions with no data persistence.
- Missing application structure and real media/data behavior.

The current HTML can be opened for visual review, but a conversion is required for implementation.

## Recommended implementation strategy

1. **Choose the target framework**
   - Use React/Next.js or a React/Vite stack unless there is an existing application constraint.
   - Create a root route layout containing sidebar and top bar.

2. **Create a real design-system foundation**
   - Add a local Tailwind or CSS configuration from the exported palette.
   - Centralize typography, spacing, radius, and semantic colors.
   - Package `AppShell`, `Sidebar`, `TopBar`, `Breadcrumb`, `Button`, `Card`, `Input`, `Badge`, `Table`, `Tabs`, `Modal`, and `Progress` components.

3. **Normalize routes**
   - Replace exported CamelCase sibling links with application routes.
   - Suggested route shape:

```text
/dashboard
/learning
/courses
/courses/:courseId
/pathways
/pathways/:pathwayId
/programmes
/programmes/:programmeId
/programmes/:programmeId/editor
/resources
/analytics
/settings
/lessons/:lessonId
/quizzes/:quizId
/assignments/:assignmentId
```

4. **Implement static shell and content first**
   - Convert each export into a page component.
   - Reuse the shell and common components rather than preserving repeated markup.
   - Preserve the desktop/mobile breakpoint behavior and lesson-player collapsed state.

5. **Add real data contracts**
   - Define courses, lessons, modules, pathways, programmes, units, resources, quizzes, assignments, and progress types.
   - Use these models across list/detail/learning/editor pages.

6. **Implement interactions incrementally**
   - Replace DOM toggles with framework state.
   - Add search/filter state and real media controls.
   - Implement persistence for lesson notes/completion.
   - Add programme hierarchy editing and save behavior.
   - Add form validation and accessible dialogs/dropdowns.

7. **Harden assets and accessibility**
   - Move shared assets to a public assets directory.
   - Localize fonts or use a maintained package/font strategy.
   - Use semantic controls and accessible focus management.
   - Validate keyboard navigation and mobile layout.

8. **Verify in browser**
   - Test all routes and screen states at mobile, tablet, desktop, and wide desktop widths.
   - Verify all 14 pages against the PNG previews before adding dynamic functionality.

## Audit conclusion

The Stitch export provides a cohesive visual prototype and a clear information architecture. It is strongest as a design reference and weakest as deployable source. The main conversion task is not restyling; it is extracting the repeated shell and component patterns, establishing routes and data models, replacing CDN Tailwind with a build pipeline, and implementing the numerous interactions that are currently simulated in the HTML.
