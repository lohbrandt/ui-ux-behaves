# Design-system mapping: IBM Carbon (React)

A filled-in example of `skills/ui-ux/references/design-system-mapping.md` for `@carbon/react`, taken
from a production business application. Copy it into your design-system skill and adjust the right
column to your own wrappers. "Your …" marks a small component of your own that Carbon does not ship;
the note says what it has to do. Copy wording lives in your translation files, not here.

<!-- behave-keys:start -->
| Key | Component / pattern | Notes |
|---|---|---|
| `view.zoom` | Carbon type tokens are `rem`-based; keep them, never fixed `px` fonts. `g10`/`g100` themes via `prefers-color-scheme` with a per-user override; `UIShell` header stays one row (48 px) | Check `user-scalable` is not set to `no`; test at 320 CSS px |
| `touch.target` | `Button size="lg"` (48 px) for the main action, `md` (40 px) only with a padded hit area of 44 px; `IconButton size="lg"`; clickable rows via the whole `StructuredListRow` or `ClickableTile`. Your "Larger controls" setting switches a density class (`xl` buttons, `DataTable size="xl"`) | No `sm` or `xs` controls on touch screens; keep `danger` buttons apart with spacing 05 or more |
| `control.visible` | `Button` with text; `Button renderIcon` (icon plus text) instead of a bare `IconButton`; where an `IconButton` stays, its `label` is also shown as text under the icon unless the person chose "Icons only". `HeaderMenuButton` with the visible word "Menu"; row actions in a visible `OverflowMenu` or buttons, never on hover only | Carbon shows `IconButton` labels as tooltips: a tooltip is not a visible label |
| `change.familiar` | Signpost at the old place: `Callout kind="info"` (or `InlineNotification` with a close button, `notice.close`) and a `Link` "Take me there"; your per-user "Previous layout" switch in the personal settings | No `Modal` tour on start |
| `page.loading` | `SkeletonText`, for tables `DataTableSkeleton`, inside a region with `aria-busy="true"` and a visually hidden `role="status"` "Loading" | Never `Loading` (overlay spinner) over the page |
| `page.error` | `InlineNotification kind="error" lowContrast` + `Button kind="tertiary"` "Try again" | No `ActionableNotification`: it moves focus. Not for 403/404 |
| `page.noAccess` | Whole page: your no-access route. Area (HTTP 403): `Callout kind="info"` with the reason and a way back | No "Try again": a second attempt changes nothing |
| `page.hint` | `Callout` (info) at the top of the page, dismissible per user | |
| `notice.close` | `IconButton kind="ghost" size="sm"` with `Close` icon and label "Dismiss hint", top right of the `Callout`, last in the DOM; dismissed state in the user's server-side settings; your "Show hints again" in the personal settings | `Callout` ships no close button. `hideCloseButton` on `InlineNotification`/`ToastNotification` only for status, error or lock |
| `hint.collect` | `IconButton kind="ghost" size="lg"` with `Information` icon and `badgeCount` in the `PageHeader`, list in `Popover`/`PopoverContent` directly below it | Your registry: dismissed hints and suggestions of the page register there |
| `hint.transition` | Web Animations from the hint to the (i), `$duration-slow-01` and `motion(exit, expressive)`; then `focus()` on the (i) and a polite `role="status"` region | No animation under `prefers-reduced-motion` |
| `hint.ticker` | Your ticker: a `button` next to the (i) with `aria-live="off"`, hidden below the `lg` breakpoint, interval about 8 s, paused on hover/focus | Off with `prefers-reduced-motion`; per-user switch in the settings |
| `status.saving` | `InlineLoading` with `aria-live="polite"` ("Saving…", "Saved 10:42") | |
| `status.success` | `InlineNotification kind="success"` or `ToastNotification lowContrast` with `role="status"`, `timeout` ≥ 10000 | |
| `status.warning` | `Callout kind="warning"` | |
| `status.error` | `InlineNotification kind="error" lowContrast`, the way out in `subtitle` | |
| `status.live` | Server push (WebSocket/SSE) that invalidates the affected queries | |
| `notice.new` | `HeaderGlobalAction` (bell) with the unread count in its `aria-label` and a badge; one visually hidden `role="status"` announcement | No `ToastNotification` per notification |
| `notice.panel` | `HeaderPanel` at the bell: latest ten, deadlines on top with `Tag`, unread as `Tag`; focus on the panel heading, Escape returns focus to the bell | "Show all" links to the full list page |
| `notice.due` | `ToastNotification lowContrast` with `role="status"`, `timeout` ≥ 10000 and a `Button kind="ghost"` "View notifications", once a day | No `ActionableNotification`: it moves focus |
| `status.stale` | `InlineNotification kind="info"` "Changed meanwhile" + `Button kind="ghost"` "Reload" | |
| `status.conflict` | Your conflict view: both values side by side, choose per field | |
| `status.offline` | `InlineNotification kind="warning"`; reload after reconnect | |
| `status.tag` | `Tag size="sm"` with text, colour only as a supplement | |
| `signal.redundant` | `HeaderGlobalAction` count / `InlineNotification` always; sound, vibration (`navigator.vibrate`) and flash as per-user, per-kind `Toggle`s in the personal settings | `Tag` with text, never colour alone |
| `contact.textRoute` | Help panel with `Link`s to chat, contact form and email next to the phone number, answer time in `helperText`; verification by email/app code, no CAPTCHA puzzle; `RadioButtonGroup` "Contact me by" in the profile | |
| `time.ownPace` | Warning 2 minutes ahead: `Modal` (not `danger`) with the primary button "I need more time"; draft kept on the server and restored after sign-in. Messages with content to keep: `InlineNotification` or `ActionableNotification` without `timeout` | Never a `ToastNotification` with `timeout` for a code or reference number |
| `message.genuine` | Standing line: `Callout kind="info"` at sign-in and at payments ("We never ask for your code by phone or email"). Risky change: `Modal` naming the consequence, then a pending `Tag` with "Undo" until the waiting period ends; the same message in the bell panel (`notice.panel`) | Copy and sender rules live in your message templates, not in Carbon |
| `field.focus` | Carbon focus ring (token `$focus`) | Never override it |
| `field.validating` | `InlineLoading` below the field | |
| `field.valid` | `helperText` with the result | Carbon has no success state on fields |
| `field.invalid` | `invalid` + `invalidText` | Replaces `helperText` |
| `field.warning` | `warn` + `warnText` | |
| `field.optional` | `labelText` ends with "(optional)" | |
| `field.readonly` | `readOnly` + `helperText` with the reason | |
| `field.disabled` | `disabled` only with a reason next to it | Prefer `readOnly` |
| `field.override` | `warn` + `Button kind="ghost"` "Use anyway" | |
| `field.repeatedError` | `invalidText` with an example + `Link` to the help page | |
| `form.dirty` | A visible mark ("Unsaved changes") + `beforeunload` | |
| `form.dirtyGuard` | Router blocker + `Modal` ("Discard changes" / "Keep editing") | |
| `form.submitting` | `Button` showing `InlineLoading` instead of its text | `disabled` only while sending |
| `form.submitSuccess` | As `action.success` | |
| `form.submitFailed` | `InlineNotification kind="error"` above the buttons + "Try again" | Input stays |
| `form.errorSummary` | `InlineNotification kind="error"` at the top with a list of `Link`s to the field ids; focus moves there | |
| `form.autosave` | Debounced save + `InlineLoading` status ("Saved 10:42") | |
| `flow.steps` | `ProgressIndicator` with `ProgressStep label` (step names in words) plus a text "Step 2 of 4"; one `Form` per step; `Button kind="secondary"` "Back" left of the primary button on every step; summary as `StructuredList` with a `Link` "Change" per section; confirmation as a page of its own | `ProgressIndicator` alone is not the step count for screen readers; put it in the heading too |
| `media.pauseOnInput` | `onFocus` of the text field calls `pause()` on every playing `<video>`/`<audio>` and stops auto-advance; no Carbon component | Never call `play()` on blur or submit |
| `media.altText` | `FileUploader` preview + `TextArea labelText="Image description"` per image, `Checkbox` "Decorative, no description needed", `Button kind="ghost"` "Suggest a description"; reminder as `InlineNotification kind="info"` in the composer; `Tag` "ALT" on posted images | Never prefill the suggestion; never block posting |
| `media.captions` | Your player with `<track kind="captions">` (WebVTT), a captions `IconButton` (`ClosedCaption` icon) always visible, review step as an editable list of cues; transcript in an `Accordion` or below the player | No Carbon component for the player; caption style from `::cue` and the system setting |
| `date.single` | `DatePicker datePickerType="simple"` (known date) or `"single"` (with calendar) | flatpickr reads only the set format; tolerant parsing (`5.3.80`) needs `parseDate` |
| `date.dateTime` | `DatePicker` + `TimePicker` | |
| `date.range` | `DatePicker datePickerType="range"` (one picker, two `DatePickerInput`) | |
| `date.relative` | `Dropdown` + `NumberInput` | No calendar |
| `date.preset` | `Dropdown` with presets before the range picker; "Custom range" last | |
| `date.unavailable` | `minDate` / `maxDate`, flatpickr `disable` for holidays and closing days | |
| `date.invalid` | `invalid` + `invalidText` on `DatePickerInput` | |
| `table.loading` | `DataTableSkeleton` | |
| `table.empty` | Your table wrapper: sentence what appears here + primary action if allowed | |
| `table.noResults` | Your table wrapper: "No results for …" + `Button kind="ghost"` "Reset filters" | Not the same as empty |
| `table.loadError` | `InlineNotification kind="error"` above the table + "Reload" | |
| `table.sorted` | `isSortable`, `TableHeader` with `sortDirection` | |
| `table.filtered` | Filter flyout + filter `Tag`s, state in the URL | |
| `table.selected` | `TableSelectAll` / `TableSelectRow` (`getSelectionProps`) | Indeterminate state built in |
| `table.bulkActions` | `TableBatchActions` + `TableBatchAction` (`getBatchActionProps`) | |
| `table.rowActions` | `OverflowMenu` per row; destructive item `isDelete` + `hasDivider` at the bottom | A link in the first cell opens the record |
| `table.inlineEdit` | Fields inside `TableCell`, saved per row | |
| `cell.invalid` | `invalid` + `invalidText` on the field in the cell | |
| `table.expanded` | `TableExpandRow` / `TableExpandedRow` | |
| `table.scale` | `Pagination` with `itemRangeText` | |
| `table.density` | `size` of `DataTable` | |
| `table.columns` | Column chooser with a priority per column; minor columns hidden below `lg` | |
| `action.primary` | `Button kind="primary"` (also without `kind`, the Carbon default) or `primaryButtonText` on `Modal`, one per area. Area boundaries: `Modal`, `ComposedModal`, `TabPanel`, `TableContainer`, `Tile`, `<section>`, `<aside>`; a component counts with the components it renders. Check it on the parsed component tree, not with a pattern per file | Verb + noun |
| `action.secondary` | `Button kind="secondary"` / `"tertiary"` / `"ghost"` | |
| `action.danger` | `Button kind="danger"` (in a dialog) / `"danger--ghost"`; in a menu `OverflowMenuItem isDelete` | |
| `action.hidden` | Permission check hides the control; the server checks again | |
| `action.blocked` | `Callout` with the reason, who can help and a way out; button with `aria-describedby` | |
| `action.pending` | `InlineLoading` inside the button | |
| `action.warn` | `Callout kind="warning"` at the object; in a dialog `InlineNotification kind="warning"` | |
| `action.notice` | `Callout kind="info"` or `helperText` | |
| `action.confirm` | `Modal danger` with the consequence in the text; focus returns to the launcher | |
| `action.confirmTyped` | `Modal danger` with a `TextInput`; button enabled once the name matches | |
| `action.success` | `ToastNotification kind="success" lowContrast` (`role="status"`), next step in `subtitle` | |
| `action.undo` | `ToastNotification` with `Button kind="ghost"` "Undo", without `timeout` (stays until closed, `time.ownPace`) | Never `ActionableNotification` (moves focus) |
| `action.deactivate` | Action "Deactivate" instead of "Delete", status as `Tag` | |
| `action.failed` | `InlineNotification kind="error"` where the action was + "Try again" | |
| `ai.suggestion` | `AILabel` (with `AILabelContent` naming the basis and the difference) as the field's `decorator`; after accepting, `revertActive` + `onRevertClick` restores the person's value; "Show AI suggestion" as `Button kind="ghost"` | Never write the suggestion into the field's `value` before the person accepts it |
| `help.trustedPerson` | Your "People who help me" page: `StructuredList` of helpers with a level `Tag` and a `Button kind="ghost"` "End access"; invite in a `Modal` with a `RadioButtonGroup` (See, Prepare, Act for me; Prepare preselected); helper banner "You are helping …" as a persistent `Callout` in the page header; history rows name the helper | The backend enforces the levels; hiding buttons is not enough |
| `protect.scoped` | The locked control stays visible with `InlineNotification kind="info"` (or `kind="warning"`) next to it naming why, until when and a `Button kind="ghost"` way back; read-only fields use the component's `readOnly`, never `disabled` for the whole form; a wider lock shows an `ActionableNotification` at page level that disappears when the reason ends | Never a full-page `Modal` or overlay that blocks the whole product for one restricted action |
| `tab.selected` | `Tabs` + `TabList` + `TabPanels` | |
| `tab.route` | Tabs bound to the URL (search parameter or route) | |
| `tab.dirty` | Mark in the `Tab` with visually hidden text for screen readers | |
| `tab.invalid` | `Tab` with an error icon + hidden text; link from `form.errorSummary` | |
| `tab.overflow` | `TabList` scroll buttons (built in); at 375 px `contained` or a `Dropdown` | |
| `tab.disabled` | `Tab disabled` only with a reason in the panel | |
| `dialog.open` | `Modal`, `data-modal-primary-focus` on the first field or on "Cancel" | |
| `dialog.form` | `Modal` with `hasForm`; form rules from `ui-ux-form` | |
| `dialog.confirm` | As `action.confirm` | Title = question with the object |
| `dialog.busy` | Primary button with `InlineLoading`, closing blocked while sending | |
| `dialog.error` | `InlineNotification` inside `ModalBody` | |
| `dialog.nested` | Second question rendered in a portal above the open `Modal` | Avoid where possible |
| `dialog.close` | Focus returns to the launcher, with a fallback when it is gone | |
| `dialog.sidePanel` | Area next to the list in the `Grid` | |
| `chart.loading` | Carbon Charts skeleton (`options.data.loading: true`); without Charts a `SkeletonPlaceholder` sized like the chart | |
| `chart.empty` | Carbon Charts shows its empty state for empty data; put the `chart.empty` sentence as text above it, with the period filter (`date.preset`) as the way out | |
| `chart.error` | `InlineNotification kind="error"` where the chart would be + "Reload" | |
| `chart.axis` | Carbon Charts `axes.left/bottom` with `scaleType`, `includeZero: true`, `title`; numbers via `Intl.NumberFormat` | |
| `chart.legend` | Carbon Charts `legend` (position `bottom`, `truncation`); with a single series `legend.enabled: false` | |
| `chart.tooltip` | Carbon Charts `tooltip` (built in, keyboard via `accessibility`), `valueFormatter` with `Intl.NumberFormat` | |
| `chart.color` | Carbon data visualization palette (`color.scale` only with palette tokens such as `$data-01`); status via `$support-*` | |
| `chart.table` | Data table next to the chart (below on medium screens, instead of the chart on small ones) | Not the Carbon Charts toolbar: it wraps its buttons in a `div role="button"` (axe `nested-interactive`, serious); set `toolbar.enabled: false` |
| `chart.kpi` | `Tile` with `type-style('productive-heading-05')` for the number, label in `$text-secondary`, whole tile as `ClickableTile` to the list | |
| `chart.dashboard` | `Grid` with one `Column` per tile (lg 4 for key figures, lg 8 for charts), spacing `$spacing-05`, no shadows | |
<!-- behave-keys:end -->
