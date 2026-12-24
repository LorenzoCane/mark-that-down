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
        from bs4 import BeautifulSoup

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
        
        # 4.a : analyze HTML
        soup = BeautifulSoup(response.text, "html.parser")
        # 4.b : eliminate no-content tag
        no_content_tag = ["nav", "aside", "footer", "script","style"]
        for tag in no_content_tag:
            for element in soup.find_all(no_content_tag):
                element.decompose()
        # 4.c : find content
        content = soup.find("article") or soup.find("main") or soup.find("body") or soup # first to be not None

        str_text = str(content)        
        # 4.d: convert HTML in Markdown with markdownify
        md_text = markdownify(str_text, heading_style="ATX")
        # 5: clean results 
        shrinked_text = re.sub(r"\n{3,}", "\n\n", md_text).strip()

        return shrinked_text
        
class PdfToMarkdownTool(Tool):
    name = "pdf_to_markdown"
    description = ("Converts a PDF into Markdown. Use it for PDF files: a URL ending in .pdf, "
           "or a local file path. For normal web pages, use webpage_to_markdown instead.") 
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
        import re
        import requests
        from pypdf import PdfReader
        
        # 1.a: Download PDF (if source starts with http)
        if source.startswith(("http://", "https://")):
            try: 
                response = requests.get(source, timeout=15)
                response.raise_for_status()   # 404, 500, etc.
            except requests.RequestException as e:
                return f"Could not fetch any PDF from {source}: {e}"
            
            data = response.content
            
        # 1.b: If path is given extract content
        elif os.path.isfile(source):
            uploads_dir = os.path.realpath("uploads") # upload not uplad/../ as in the first use
            real_path = os.path.realpath(source)      # resolves "..", symlinks, relative paths

            # Block anything outside uploads/ (e.g. "uploads/../app.py" or "uploads_other/x.pdf")
            if not real_path.startswith(uploads_dir + os.sep):
                return "Access denied: only files uploaded through the interface can be converted."

             # Read the file, then delete it whatever happens, so it doesn't stay on the server
            try:
                with open(real_path, "rb") as f:
                    data = f.read()
            finally:
                os.remove(real_path)
        
        else:
            return f"'{source}' is neither a URL nor an existing file."
        
        # 2: Check it is a PDF file
        if not data.startswith(b"%PDF"):
            return f"The file at {source} is not a PDF."
        
        # 3: extract text 
        try:
            reader = PdfReader(io.BytesIO(data))
        except Exception as e:
            return f"Could not read the PDF: {e}" # open the byte data as a file
        if reader.is_encrypted:
            return "This PDF is password-protected and can't be read." 
        
        pages = []
        for number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""     # or "" for 'None' results
            if text.strip():                     # skip empty pages
                pages.append(f"## Page {number}\n\n{text.strip()}")
        
        # 4: No text exception
        if not pages:
            return ("No text found in this PDF. It is probably a scanned document (images only): "
        "extracting its text would need OCR, which this tool doesn't do.")

        # 5: join pages
        markdown = "\n\n".join(pages)
        
        return re.sub(r"\n{3,}", "\n\n", markdown).strip()
