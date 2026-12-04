<!-- explain-like-i-am-5 -->
# Acme Notes Helper

[![Version](https://example.com/badges/acme-notes-helper/version.svg)](https://example.com/acme/notes-helper/releases)

Acme Notes Helper is an extension (an add-on that gives VS Code a new ability) for writing notes in Markdown (a simple text format for notes, saved in files that end in `.md`). It tidies your notes when you save them, helps you start a new note for each day, and shows which notes link to the one you are reading.

## Features

- **Tidy notes on save.** Each time you save a `.md` file in your notes folder, the extension fixes its formatting. It uses a fixed set of rules and needs no setup.
- **Daily notes.** Run the command "Acme Notes: New Daily Note" (its technical name is `acmeNotes.newDailyNote`), or press Ctrl+Alt+N, the keyboard shortcut set by default. It creates a new file named for today's date, in the form `notes/daily/YYYY-MM-DD.md`, from the daily template.
- **Backlinks.** A list in the Explorer sidebar shows the other notes that mention the note you have open. A note mentions another by putting its name in double square brackets, like `[[wiki-links]]`.
- **Private.** Everything stays on your computer. The extension sends no usage data and makes no network calls.

## Requirements

You need VS Code version 1.90 or newer. Nothing else needs to be installed.

## Installation

The extension's ID in the Marketplace (the store for VS Code extensions) is `acme.notes-helper`.

1. In VS Code, open the Extensions view by pressing Ctrl+Shift+X.
2. Search for `acme.notes-helper`.
3. Select **Install**.

You do not need to restart or reload VS Code. The extension turns on the first time you open a `.md` file.

If you prefer typing commands, you can install it from a terminal instead:

```bash
code --install-extension acme.notes-helper
```

## Extension Settings

These settings change how the extension behaves. You can leave them as they are. The extension works without any changes.

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `acmeNotes.notesFolder` | string | `notes` | The folder that holds your notes, named relative to your workspace (the folder you have open in VS Code) |
| `acmeNotes.formatOnSave` | boolean | `true` | Whether notes are tidied when you save. `true` means on, `false` means off |
| `acmeNotes.dailyTemplate` | string | `""` | The path to the template file used for daily notes. Leave it empty to use the built-in template |

Settings are kept in a file called `settings.json`. Here is an example of what it can look like:

```json
{
  "acmeNotes.notesFolder": "notes",
  "acmeNotes.formatOnSave": true
}
```

## Known Issues

- **Clashes with other Markdown formatters.** If another extension also tidies Markdown files, the two can get in each other's way when you save. To fix it, add this line to your `settings.json`, which tells VS Code to use Acme Notes Helper: `"[markdown]": { "editor.defaultFormatter": "acme.notes-helper" }`
- **The backlinks list covers one folder.** Backlinks are worked out separately for each folder in your workspace. If you have several folders open at once (a multi-root workspace), only the first folder is used.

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
