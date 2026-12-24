---
title: Mark That Down
emoji: 📝
colorFrom: yellow
colorTo: purple
sdk: gradio
app_file: app.py
pinned: false
license: mit
short_description: An agent that turns web pages and PDFs into Markdown
tags:
  - smolagents
  - agents
  - markdown
  - pdf
---

# Mark That Down

A code agent that converts a web page or a PDF into Markdown. Give it a URL, or upload a PDF, and it picks the right tool on its own.

Built as practice for the [Hugging Face Agents Course](https://huggingface.co/learn/agents-course), with [smolagents](https://github.com/huggingface/smolagents) and `Qwen/Qwen2.5-Coder-32B-Instruct`.

## Tools

| Tool | What it does |
|---|---|
| `webpage_to_markdown(url)` | Downloads a page, keeps the main content with BeautifulSoup (drops `nav`, `footer`, `aside`, `script`, `style`, prefers `<main>`/`<article>`), converts it with `markdownify`. Rejects non-HTML content and tells the agent to use the PDF tool instead. |
| `pdf_to_markdown(source)` | Takes a PDF from a URL or from an uploaded file, checks the `%PDF` header, extracts text page by page with `pypdf` and adds a `## Page N` heading per page. |

Both tools return readable error messages instead of raising, so the agent can react: page not found, timeout, not a PDF, password-protected PDF, PDF with no text, access denied.

## Results

Every request below finishes in **one step**: one tool call, then `final_answer`.

| Test | Tool chosen | Time | Input tokens |
|---|---|---|---|
| Web page (Agents Course intro) | `webpage_to_markdown` | 2.1 s | 2,250 |
| arXiv PDF, 15 pages ("Attention Is All You Need") | `pdf_to_markdown` | 2.8 s | 2,257 |
| Uploaded PDF | `pdf_to_markdown` | 2.4 s | 2,255 |
| Page that doesn't exist (404) | `webpage_to_markdown`, error passed to the user | 2.4 s | 2,251 |

The first version of the web test took **7 steps, ~23,000 input tokens and over 80 seconds** before failing (see below).

## Security

Uploaded files are saved on the Space's server and the Space is public. In the first version, `pdf_to_markdown` accepted any local path, so anyone could ask the agent to convert a file uploaded by someone else, or any PDF on the server.

Fixes:

- **Local paths are restricted to the uploads folder.** The path is resolved with `os.path.realpath` (which removes `..` and symlinks) and must start with the uploads folder followed by a separator, so `uploads/../app.py` and `uploads_other/x.pdf` are both rejected.
- **Uploaded files are deleted right after reading**, in a `finally` block, so they don't stay on the server even if the conversion fails.
- **The error message reveals no server paths.**

Checked on the live Space:

| Attack | Result |
|---|---|
| Convert a file uploaded earlier (`uploads/C_sharp_cert.pdf`) | Blocked: the file no longer exists |
| `pdf_to_markdown("uploads/../app.py")` | Blocked: access denied |
| `webpage_to_markdown("file:///uploads/../app.py")` | Blocked: only `http(s)` URLs are accepted |

The last case wasn't planned. The agent tried another route on its own, and an earlier check stopped it. That's *defense in depth*.

## Problems I hit and how I fixed them

- **`HfApiModel` no longer exists.** The latest smolagents renamed it `InferenceClientModel`. My previous Space still worked only because it ran an older version. Lesson: pin versions in `requirements.txt`.
- **The course's `Gradio_UI.py` breaks on new smolagents.** I switched to the built-in `smolagents.GradioUI`, which always matches the installed version.
- **400 error from the inference provider.** The request was routed to Cloudflare, which rejects list-style message content. Fixed with `flatten_messages_as_text=True`.
- **Uploaded PDFs crashed the agent** (`Cannot use images with flatten_messages_as_text=True`). The built-in UI passes uploaded files to the model as *images* as well as putting their path in the prompt. I subclassed it (`TextOnlyFilesUI`) so only the path is sent. The model doesn't need to see the PDF, the tool reads it.
- **The agent printed whole documents.** In a `CodeAgent`, only what the model prints comes back to it as an observation. Printing a full page cost ~5,000 extra input tokens. Fixed with `instructions`: pass the tool output straight to `final_answer`.
- **The agent didn't trust the tool and looped.** Asked to "check" the result, it saw messy text at the top, re-ran the tool four times, tried to reimplement it with `requests` (blocked: unauthorized import) and hit `max_steps`. The fallback answer then rewrote the whole page: 3,150 output tokens, 50 seconds. I rewrote the instructions to say that the tool output *is* the final result. Now it takes one step.
- **Site navigation in the output.** `markdownify` converts all the HTML, menus included. I added a BeautifulSoup pass that removes non-content tags and keeps the main element. Removing every `<header>` turned out to also delete article titles, because many sites put the `<h1>` in a `<header>` inside the article.

## Limitations

- On some sites (including the Hugging Face docs) the sidebar sits inside `<main>` without a `<nav>` tag, so some navigation text remains at the top.
- `pypdf` keeps the PDF's line breaks, leaves hyphenated words split and turns text inside figures into word lists. `pymupdf4llm` would give better Markdown.
- Scanned PDFs have no text layer, and the tool does no OCR.
- Pages that build their content with JavaScript may come back mostly empty.
- The agent sometimes overrides an explicit request: asked to use `webpage_to_markdown` on an arXiv PDF link, it used `pdf_to_markdown` instead. Here that's helpful, but it's worth knowing.
- The tool answers differently for "exists but outside uploads" and "doesn't exist", so someone could probe whether a file exists on the server, without reading it.
- The `Exception ignored ... Invalid file descriptor` lines in the logs come from Python 3.13's asyncio during Gradio shutdown of background connections. They're harmless.