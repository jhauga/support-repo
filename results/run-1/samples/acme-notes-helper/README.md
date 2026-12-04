<!-- explain-like-i-am-5 -->
# Acme Notes Helper

[![Version](https://example.com/badges/acme-notes-helper/version.svg)](https://example.com/acme/notes-helper/releases)

Acme Notes Helper is an add-on (called an extension) for VS Code, a free text editor. It helps you keep Markdown notes (plain text files that end in `.md`) tidy, start a fresh note for each day, and see which notes link to each other.

## What it does

- **Tidies your notes when you save.** Each time you save a `.md` file in your notes folder, Acme Notes Helper fixes its formatting. The rules are fixed and need no setup.
- **Starts a daily note.** Run "Acme Notes: New Daily Note" (its command name is `acmeNotes.newDailyNote`), or press Ctrl+Alt+N, which is the default keyboard shortcut. It creates a file named like `notes/daily/YYYY-MM-DD.md` (the date goes in place of `YYYY-MM-DD`) from the daily template.
- **Shows backlinks.** A Backlinks view appears in the Explorer sidebar. It lists the notes that mention the note you have open, using links written like `[[wiki-links]]`.
- **Stays on your computer.** It does not collect usage data (no telemetry) and does not connect to the internet (no network calls).

## Before you start

You need VS Code version 1.90 or newer. Nothing else needs to be installed first.

## Install

1. In VS Code, open the Extensions view: select the Extensions icon in the bar on the left side, or press Ctrl+Shift+X.
2. Search for "Acme Notes Helper". Its ID is `acme.notes-helper`.
3. Select **Install**.

You do not need to restart or reload VS Code. Acme Notes Helper starts working the first time you open a `.md` file.

If you prefer typing a command, this one installs it too:

```bash
code --install-extension acme.notes-helper
```

## Settings

You can change how Acme Notes Helper behaves in your `settings.json` file (the file where VS Code keeps your settings). These are the available settings:

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `acmeNotes.notesFolder` | string | `notes` | The folder that holds your notes, written relative to your workspace (the folder you have open in VS Code) |
| `acmeNotes.formatOnSave` | boolean | `true` | Whether notes are tidied when you save. `true` means on, `false` means off |
| `acmeNotes.dailyTemplate` | string | `""` | The path to the template used for daily notes. Leave it empty to use the built-in template |

Example `settings.json`:

```json
{
  "acmeNotes.notesFolder": "notes",
  "acmeNotes.formatOnSave": true
}
```

## If something goes wrong

### Another Markdown formatter fights with Acme Notes Helper when you save

Two formatting add-ons can conflict. To make Acme Notes Helper the one that is used, add this line to your `settings.json`:

```json
"[markdown]": { "editor.defaultFormatter": "acme.notes-helper" }
```

### Backlinks only work for one folder

The backlinks list is built separately for each workspace folder. If you have several folders open together (a multi-root workspace), it only covers the first folder.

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
