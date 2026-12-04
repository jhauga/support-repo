<!-- explain-like-i-am-5 -->
# Contoso Clipper

Contoso Clipper saves a web page, or the part of it you select, to your Contoso Notes account, so you can read it later on any device.

## What it does

When you find an article or a recipe you want to keep, Contoso Clipper saves a copy to your account in one click. You can then open it in the Contoso Notes app on your phone or computer, even when you are offline.

## Before you start

You need:

- A Contoso Notes account. You can create one for free at [example.com/signup](https://example.com/signup).
- A desktop web browser that can add extensions from an extension store.

Installing takes about two minutes.

## Install

1. Open the [Contoso Clipper page](https://example.com/clipper) in your browser's extension store.
2. Select **Add to browser**.
3. When your browser asks for permission, select **Add extension**.

You should see the Contoso Clipper icon, a small green paper clip, in your browser's toolbar. A **Clip** button also appears in the lower-right corner of each page you open.

## Use it

1. Open a page you want to keep.
2. Select the **Clip** button in the lower-right corner of the page.

After a moment, the button reads **Saved**, and the page shows up in the Contoso Notes app.

To save only part of a page, select that text first, then select **Clip**.

## Settings

To open the Contoso Clipper settings page, right-click the Contoso Clipper icon in the toolbar and select **Options**. The page has these settings:

- **Save images**: keeps the pictures on a page as well as the text.
- **Show the Clip button on every page**: puts the **Clip** button in the corner of each page you open.
- **Open saved pages in the app**: opens each page you save in the Contoso Notes app right away.

## If something goes wrong

### The Contoso Clipper icon is missing from the toolbar

Your browser may have put it away with its other extensions.

1. Select the extensions icon in your browser's toolbar.
2. Next to Contoso Clipper, select the pin icon.

The green paper clip now shows in the toolbar.

### The Clip button does not appear on pages

The **Clip** button only shows if a setting is turned on.

1. Right-click the Contoso Clipper icon in the toolbar and select **Options** to open the settings page.
2. Turn on **Show the Clip button on every page**.
3. Reload the page you were on.

The **Clip** button now shows in the lower-right corner of the page.

### Saving fails with "Sign in to save"

Contoso Clipper has lost the connection to your account.

1. Select the Contoso Clipper icon in the toolbar.
2. Select **Sign in**.
3. Enter the email address and password of your Contoso Notes account.

When you are signed in, the Contoso Clipper menu shows your email address.

## For Developers

Contoso Clipper is a browser extension written in TypeScript.

```bash
git clone https://example.com/contoso/clipper.git
cd clipper
npm install
npm run build
```

Load `dist/` as an unpacked extension to test a local build.

The sync tests call the Contoso Notes API (`https://api.example.com/v2`) and need a personal access token with the `clips:write` scope. Create one in Contoso Notes under **Account** > **Developer settings** > **Tokens**, then run:

```bash
npm test -- --token <your-token>
```

Never commit a token. Tests that do not call the API run with `npm run test:unit`.
