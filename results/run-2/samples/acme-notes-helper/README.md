<!-- explain-like-i-am-5 -->
# Acme Notes Helper

[![Version](https://example.com/badges/acme-notes-helper/version.svg)](https://example.com/acme/notes-helper/releases)

Acme Notes Helper is an add-on for VS Code that helps you keep your Markdown notes (plain text files ending in `.md`) tidy and connected. It tidies each note when you save, makes a fresh note for each day, and shows which notes link to the one you are reading.

## What it does

- **Tidies your notes when you save.** Every time you save a `.md` file in your notes folder, Acme Notes Helper fixes its formatting for you. It uses its own fixed set of rules, and you do not need to set anything up.
- **Starts a note for each day.** Run the command "Acme Notes: New Daily Note" (its technical name is `acmeNotes.newDailyNote`), or press Ctrl+Alt+N, which is the default shortcut. It creates a file named `notes/daily/YYYY-MM-DD.md` (the year, month, and day) from the daily template.
- **Shows which notes link to this one.** A Backlinks list appears in the Explorer sidebar. It lists the notes that mention the note you have open, using links written as `[[wiki-links]]`.
- **Stays on your computer.** It collects no usage data and makes no network calls.

## Before you start

You need VS Code version 1.90 or newer. Nothing else needs to be installed.

## Install

1. In VS Code, open the Extensions view: select the Extensions icon in the bar on the left side, or press Ctrl+Shift+X.
2. Search for "Acme Notes Helper". Its ID is `acme.notes-helper`.
3. Select **Install**.

You do not need to restart or reload VS Code. Acme Notes Helper starts working the first time you open a `.md` file.

If you prefer to type a command, this does the same thing:

```bash
code --install-extension acme.notes-helper
```

## Settings

You can leave every setting as it is. If you want to change one, these are the options. Each setting is shown with its name, the kind of value it takes, and its default.

| Setting | Type | Default | What it does |
| --- | --- | --- | --- |
| `acmeNotes.notesFolder` | string (text) | `notes` | The folder, inside your workspace, where your notes live |
| `acmeNotes.formatOnSave` | boolean (on or off) | `true` | Tidies notes when you save them |
| `acmeNotes.dailyTemplate` | string (text) | `""` | The path to the template for daily notes. Leave it empty to use the built-in template |

Settings are stored in a file called `settings.json`. Here is an example:

```json
{
  "acmeNotes.notesFolder": "notes",
  "acmeNotes.formatOnSave": true
}
```

## If something goes wrong

### Another tool also tidies my notes when I save

Acme Notes Helper can clash with other Markdown formatters, which are add-ons that tidy Markdown on save. To make Acme Notes Helper the one that is used, add this line to `settings.json`:

```json
"[markdown]": { "editor.defaultFormatter": "acme.notes-helper" }
```

### Backlinks only show notes from one folder

The Backlinks list covers one workspace folder at a time. If your workspace has several folders (a multi-root workspace), it uses the first folder only.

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
