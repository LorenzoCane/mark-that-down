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

A small code agent that converts a web page or a PDF into clean Markdown. Give it a URL or a PDF and it picks the right tool on its own.

Built as practice for the [Hugging Face Agents Course](https://huggingface.co/learn/agents-course), with [smolagents](https://github.com/huggingface/smolagents).

## Tools

| Tool | What it does |
|---|---|
| `webpage_to_markdown(url)` | Downloads a web page and converts its HTML to Markdown with `markdownify`. Rejects non-HTML content (for example a PDF link) and tells the agent to use the PDF tool instead. |
| `pdf_to_markdown(source)` | Takes a PDF from a URL or a local path, checks it really is a PDF (`%PDF` header), and extracts the text page by page with `pypdf`, adding a `## Page N` heading for each page. |

Both tools return readable error messages instead of raising exceptions, so the agent can react: page not found, timeout, not a PDF, password-protected PDF, PDF with no text.

## Limitations

- Scanned PDFs (images only) have no text layer, and the tool does no OCR.
- Pages that build their content with JavaScript may come back mostly empty, because the tool reads the raw HTML.
- Long documents produce long Markdown, which uses a lot of tokens if passed back to the model.