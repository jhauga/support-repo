<!-- explain-like-i-am-5 -->
# Acme Notes Helper

[![Version](https://example.com/badges/acme-notes-helper/version.svg)](https://example.com/acme/notes-helper/releases)

Acme Notes Helper is an extension (an add-on that gives VS Code a new ability) for writing Markdown notes. It tidies your notes when you save, helps you start a daily note, and shows which notes link to the one you are reading.

## Features

- **Tidy on save.** Each time you save a `*.md` file in your notes folder, the extension cleans up its formatting. It uses a fixed set of rules, so there is nothing to set up.
- **Daily notes.** Run "Acme Notes: New Daily Note" (its internal name is `acmeNotes.newDailyNote`), or press Ctrl+Alt+N, which is the default shortcut. The extension creates `notes/daily/YYYY-MM-DD.md` from the daily template.
- **Backlinks view.** A list in the Explorer sidebar shows the notes that point to the note you have open. A note points to another with a `[[wiki-link]]`.
- **Private by design.** The extension has no telemetry (it does not report your usage) and makes no network calls. Everything stays on your computer.

## Requirements

You need VS Code version 1.90 or newer. Nothing else needs to be installed.

## Installation

The extension's Marketplace ID is `acme.notes-helper`.

1. In VS Code, open the Extensions view by pressing Ctrl+Shift+X.
2. Search for `acme.notes-helper`.
3. Select **Install**.

You do not need to reload VS Code. The extension turns on the first time you open a `.md` file.

If you prefer the command line, you can install it with this command instead:

```bash
code --install-extension acme.notes-helper
```

## Extension Settings

These settings change how the extension behaves. You do not have to change any of them.

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `acmeNotes.notesFolder` | string | `notes` | The folder that holds your notes, written relative to your workspace folder |
| `acmeNotes.formatOnSave` | boolean | `true` | Whether notes are tidied when you save them |
| `acmeNotes.dailyTemplate` | string | `""` | The path to the template for daily notes. If left empty, the built-in template is used |

Here is an example of how these settings look in your `settings.json` file:

```json
{
  "acmeNotes.notesFolder": "notes",
  "acmeNotes.formatOnSave": true
}
```

## Known Issues

- **Another Markdown formatter is installed.** Two formatters can clash when you save. To fix it, add `"[markdown]": { "editor.defaultFormatter": "acme.notes-helper" }` to your `settings.json` file. This tells VS Code to use Acme Notes Helper for Markdown files.
- **Backlinks and multiple folders.** The backlinks list is built separately for each workspace folder. If your workspace has several folders (a multi-root workspace), the list covers the first folder only.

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
