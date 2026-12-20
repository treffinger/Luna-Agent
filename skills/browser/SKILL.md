---
name: "browser"
description: Where files created by the browser tools (browser_*) end up and how to use them in the terminal workspace. Read it before taking screenshots, saving PDFs or downloading files with the browser.
---

# Browser files

The browser runs in its own container, not in your terminal workspace. The only shared place is `/mnt/browser`: the browser writes there, the workspace can read it.

## Screenshots

Call `browser_take_screenshot` **without** `filename`. Only then does the result contain the image, so you can see it. The file is saved in `/mnt/browser` anyway, and the result names it.

With a `filename` you get only the path, not the image. Never describe a screenshot you have not seen.

Only your most recent images stay visible. To see an older screenshot again, pass its path in `/mnt/browser` to `view_image`.

## Saving other files

- For PDFs and other files, pass a plain file name such as `filename: "report.pdf"`. The file is then available at `/mnt/browser/report.pdf`.
- A relative path in a browser tool result is relative to `/mnt/browser`: `./page.png` means `/mnt/browser/page.png`.
- Do not pass paths of the workspace such as `/home/agent/...`. The browser cannot write there.
- All agents share this directory, so choose a descriptive file name that does not overwrite another file.

## Using files

- To send a file to the user, pass its path in `/mnt/browser` to `send_file`. No copy is needed. If you do not have that tool, report the path to whoever gave you the task.
- `/mnt/browser` is read-only in the workspace. Copy a file to your home directory before you change it.

## Do not return file contents as text

Never return a screenshot or another binary file as base64 or raw text, for example through `browser_run_code_unsafe` or `cat`. It floods your context. Save it to a file and work with its path.

## Limits

The browser cannot open files from the workspace, including the user's attachments.
