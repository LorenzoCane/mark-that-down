from smolagents import Tool


class WebpageToMarkdownTool(Tool):
    name = "webpage_to_markdown"
    description = ("Converts a web page into Markdown. "
                    "Accepts an http(s) URL. Returns the Markdown text.")   

    inputs = {
        "url": {
            "type": "string",
            "description": "An http(s) URL of a web page",  
        },
    }
    output_type = "string"

    def forward(self, url: str) -> str:
        import requests
        from markdownify import markdownify
        import re

        # 1: check url begins with http:// o https://
        if not url.startswith(("http://", "https://")):
            return "Invalid input: expected a URL starting with http:// or https://."
        # 2: Fetch URL
        try:
            response = requests.get(url, timeout=15)
            response.raise_for_status()   # 404, 500, etc.
        except requests.RequestException as e:
            return f"Could not fetch {url}: {e}"
        # 3 : Check content
        if "text/html" not in response.headers.get("Content-Type", ""):
            return "This URL is not a web page (maybe a PDF?). Use the PDF tool instead."
        # 4: conversi HTML in Markdown with markdownify
        md_text = markdownify(response.text, heading_style="ATX")
        # 5: clean results 
        shrinked_text = re.sub(r"\n{3,}", "\n\n", md_text).strip()

        return shrinked_text
        
    class PdfToMarkdownTool(Tool):
        name = "pdf_to_markdown"
        description = ("Converts a PDF into Markdown. Use it for PDF files: a URL ending in .pdf, "
               "or a local file path. For normal web pages, use webpage_to_markdown instead.")  # TODO: cosa fa e quando usarlo (URL di un PDF o file locale)

        inputs = {
            "source": {
                "type": "string",
                "description": "PDF file path or URL", 
            },
        }
        output_type = "string"

        def forward(self, source: str) -> str:
            import io
            import os
            import requests
            from pypdf import PdfReader
            chunk_size = 2000

            # 1.a: Download PDF (if source starts with http)
            if source.startswith(("http://", "https://")):
                try: 
                    response = requests.get(url, timeout=15)
                    response.raise_for_status()   # 404, 500, etc.
                except requests.RequestException as e:
                    return f"Could not fetch any PDF from {source}: {e}"
                
                data = response.content
                
            # 1.b: If path is given extract content
            elif os.path.isfile(source):
                with open(source, "rb") as f:
                    data = f.read()
            
            else:
                return f"'{source}' is neither a URL nor an existing file."
            
        # TODO 3: controlla che sia davvero un PDF
        # TODO 4: estrai il testo pagina per pagina
        # TODO 5: se non c'è testo, restituisci un messaggio chiaro
        # TODO 6: unisci le pagine e restituisci il Markdown
        ...