---
name: "browser"
description: How to search the web and read pages quickly with the browser tools, and where the files they create end up. Read it before you research something on the web, take screenshots, save PDFs or download files with the browser.
---

# Working with web pages

## Searching

- Use a search engine to find pages. Do not open addresses you only remember or guess: they may be outdated, wrong or belong to someone else.
- If a page answers with a captcha, 403 or 429, do not try to get around it. Use another source.
- Do not fetch web pages from the terminal: the workspace normally has no internet access.

## Reading pages

- `browser_navigate` may return only a link to the snapshot. Call `browser_snapshot` to see the page, on large pages with `depth` or `target`, or look for a text with `browser_find`.
- To extract data, call `browser_evaluate` **without** `filename`: the result then comes back directly. With a `filename` you need a second call to read the file, so use it only for results that are too large to return.
- Return only the fields you need, not whole HTML blocks or all elements of a page.
- If a page loads its content with JavaScript, the data is often already in a global variable or in the text of the page. Look there before you click through the page.

## Clicking

- Close a cookie banner before you click anything else, because it covers the page and blocks clicks. Decline optional cookies if you can.
- In `browser_run_code_unsafe`, give every click and wait a short timeout, for example `click({ timeout: 5000 })`. The default is 30 seconds.
- If a click fails, find out why before you repeat it.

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
