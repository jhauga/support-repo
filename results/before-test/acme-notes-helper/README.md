# Acme Notes Helper

[![Version](https://example.com/badges/acme-notes-helper/version.svg)](https://example.com/acme/notes-helper/releases)

Markdown notes extension for VS Code: format-on-save, daily notes, backlinks.

## Features

- Format-on-save for `*.md` files under the notes folder. Opinionated rules, zero config.
- Daily notes: "Acme Notes: New Daily Note" (`acmeNotes.newDailyNote`), default keybinding Ctrl+Alt+N. Creates `notes/daily/YYYY-MM-DD.md` from the daily template.
- Backlinks view in the Explorer sidebar. Lists notes that reference the active note via `[[wiki-links]]`.
- Local-only. No telemetry, no network calls.

## Requirements

VS Code 1.90+. No runtime deps.

## Installation

Marketplace ID: `acme.notes-helper`. Extensions view (Ctrl+Shift+X), search, Install. CLI:

```bash
code --install-extension acme.notes-helper
```

No reload needed. Activates on first `.md` open.

## Extension Settings

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `acmeNotes.notesFolder` | string | `notes` | Workspace-relative notes root |
| `acmeNotes.formatOnSave` | boolean | `true` | Format notes on save |
| `acmeNotes.dailyTemplate` | string | `""` | Template path for daily notes; empty = built-in |

Example `settings.json`:

```json
{
  "acmeNotes.notesFolder": "notes",
  "acmeNotes.formatOnSave": true
}
```

## Known Issues

- Conflicts with other Markdown formatters on save. Fix: `"[markdown]": { "editor.defaultFormatter": "acme.notes-helper" }` in `settings.json`.
- Backlinks index is per workspace folder. Multi-root workspaces: first folder only.

## For Developers

Build from source:

```bash
git clone https://example.com/acme/notes-helper.git
cd notes-helper
npm install
npm run build
npx vsce package
```

`npx vsce package` writes `notes-helper-1.4.0.vsix`. Install a local build with `code --install-extension notes-helper-1.4.0.vsix`. Run the tests with `npm test`; they need VS Code 1.90 or newer.

Report issues at [example.com/acme/notes-helper/issues](https://example.com/acme/notes-helper/issues).
