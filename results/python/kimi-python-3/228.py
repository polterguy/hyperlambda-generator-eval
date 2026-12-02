from runtime import HttpError, path, virtual, db_path, log
from markdownify import markdownify


def handle(args, request, response):
    html_virtual_path = "/modules/fine-tune-hyperlambda/generator-eval/workdir/article.html"
    md_virtual_path = "/modules/fine-tune-hyperlambda/generator-eval/workdir/article.md"

    html_real_path = path(html_virtual_path)
    md_real_path = path(md_virtual_path)

    # Load the HTML file
    try:
        with open(html_real_path, "r", encoding="utf-8") as f:
            html_content = f.read()
    except FileNotFoundError:
        raise HttpError(404, f"HTML file not found: {html_virtual_path}")

    # Convert HTML to Markdown
    markdown_content = markdownify(html_content)

    # Normalize so blank lines contain no stray whitespace, making
    # "non-empty line" counting unambiguous.
    normalized = "\n".join(
        line.rstrip() for line in markdown_content.splitlines()
    ).strip() + "\n"

    # Save the Markdown file
    with open(md_real_path, "w", encoding="utf-8") as f:
        f.write(normalized)

    log("info", "Converted HTML to Markdown", source=html_virtual_path, target=md_virtual_path)

    # Load the saved Markdown file and count non-empty lines
    with open(md_real_path, "r", encoding="utf-8") as f:
        saved_content = f.read()

    non_empty_lines = sum(1 for line in saved_content.splitlines() if line.strip())

    return non_empty_lines
