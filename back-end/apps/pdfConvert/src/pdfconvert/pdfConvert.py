from markdown_pdf import MarkdownPdf, Section
import pymupdf
from io import BytesIO
from pymarkdown.api import PyMarkdownApi, PyMarkdownApiException

#maybe improve the markdown check
#add Recap logo and custom styling for pdf

def valid_markdown(text: str):
    try:
        api = PyMarkdownApi()

        for i in range(1, 55):
            api.disable_rule_by_identifier(f"md{i:03d}")

        rules = ["md011",  "md037", "md038", "md039",  
                "md042", "md045", "md051", "md052"]
        
        for r in rules:
            api.enable_rule_by_identifier(r)

        scan_text = api.scan_string(text)

        if (len(scan_text.scan_failures) == 0):
            return True
        return False
    
    except PyMarkdownApiException as e:
        print(f"PyMarkdownApiException: {e}")
        return False


def run(text: str):

    if not isinstance(text, str) or (text.strip() == ""):
        raise TypeError(f"Invalid type or no text")
    

    if valid_markdown(text):

        pdf = MarkdownPdf(toc_level= 2, optimize=True)

        pdf.add_section(Section("# Recap\n\n\n" + text, toc=False))

        buff = BytesIO()
        pdf.save_bytes(buff)

        pages = pymupdf.open(stream=buff.getvalue(), filetype="pdf")

        try:
            for n, page in enumerate(pages, start=1):
                loc = pymupdf.Rect(0, page.rect.height - 50, page.rect.width  - 50, page.rect.height - 30)
                page.insert_textbox(loc, f"Recap {n}", fontsize=8, align=pymupdf.TEXT_ALIGN_RIGHT)

            return BytesIO(pages.tobytes())

        finally:
            pages.close()

    else:
        print("not a valid markdown")
        return