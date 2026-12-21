
from pathlib import Path
from html.parser import HTMLParser
from html import escape
from datetime import date

ROOT = Path(__file__).resolve().parent.parent
DIRECTORY = ROOT / "dev-deconstruct"

TEMPLATE = DIRECTORY / "index.template.html"
OUTPUT = DIRECTORY / "index.html"


class ArticleParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.metadata = {}

    def handle_starttag(self, tag, attrs):
        if tag != "meta":
            return

        attrs = dict(attrs)
        name = attrs.get("name", "")

        if name.startswith("article-"):
            self.metadata[name] = attrs.get("content", "")


def discover_articles():
    articles = []

    for folder in DIRECTORY.iterdir():
        if not folder.is_dir() or not folder.name.isdigit():
            continue

        article_file = folder / "index.html"

        if not article_file.exists():
            continue

        parser = ArticleParser()
        parser.feed(article_file.read_text(encoding="utf-8"))

        meta = parser.metadata

        if meta.get("article-status") != "published":
            continue

        try:
            article = {
                "edition": folder.name,
                "title": meta["article-title"],
                "description": meta["article-description"],
                "date": date.fromisoformat(meta["article-date"]),
                "reading_time": int(meta["article-reading-time"]),
            }

            articles.append(article)

        except (KeyError, ValueError) as error:
            print(f"Skipping edition {folder.name}: {error}")

    return sorted(
        articles,
        key=lambda article: (
            article["date"],
            int(article["edition"])
        ),
        reverse=True
    )


def render_article(article):
    edition = escape(article["edition"])
    title = escape(article["title"])
    description = escape(article["description"])

    published = article["date"]
    formatted_date = (
        f"{published:%B} {published.day}, {published.year}"
    )

    reading_time = article["reading_time"]

    return f"""
<a href="/dev-deconstruct/{edition}/" class="article-card">

    <span class="edition-label">
        Edition {edition}
    </span>

    <h2>{title}</h2>

    <p>{description}</p>

    <div class="article-meta">
        <time datetime="{published.isoformat()}">
            {formatted_date}
        </time>

        <span>{reading_time} min read</span>
    </div>

    <span class="read-more">
        Read edition &rarr;
    </span>

</a>
"""


def main():
    articles = discover_articles()

    cards = "\n".join(
        render_article(article)
        for article in articles
    )

    if not cards:
        cards = "<p>No editions have been published yet.</p>"

    template = TEMPLATE.read_text(encoding="utf-8")

    if "<!-- ARTICLE_LIST -->" not in template:
        raise RuntimeError("Article list placeholder not found.")

    generated = template.replace(
        "<!-- ARTICLE_LIST -->",
        cards
    )

    OUTPUT.write_text(generated, encoding="utf-8")

    print(
        f"Successfully generated directory "
        f"with {len(articles)} article(s)."
    )


if __name__ == "__main__":
    main()
