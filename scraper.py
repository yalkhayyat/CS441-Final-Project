import os
import time
import requests
from bs4 import BeautifulSoup

sources = [
    ("Shakespeare", "https://www.gutenberg.org/ebooks/author/65"),
    ("Poe", "https://www.gutenberg.org/ebooks/author/481"),
    ("Dickinson", "https://www.gutenberg.org/ebooks/author/996"),
    ("Frost", "https://www.gutenberg.org/ebooks/author/1091"),
    ("Whitman", "https://www.gutenberg.org/ebooks/author/600"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Referer": "https://www.gutenberg.org/",
}


def get_soup(url):
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None


def get_txt_link(book_url):
    soup = get_soup(book_url)
    if not soup:
        return None

    for link in soup.find_all("a", href=True):
        href = link["href"]
        if href.endswith(".txt") or href.endswith(".txt.utf-8"):
            if href.startswith("//"):
                return "https:" + href
            elif href.startswith("/"):
                return "https://www.gutenberg.org" + href
            return href
    return None


def main():
    base_dir = "scraped_books"
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)

    for author_name, author_url in sources:
        print(f"\n--- Processing {author_name} ---")

        author_dir = os.path.join(base_dir, author_name)
        if not os.path.exists(author_dir):
            os.makedirs(author_dir)

        soup = get_soup(author_url)
        if not soup:
            continue

        book_links = []
        for li in soup.find_all("li", class_="booklink"):
            a_tag = li.find("a", href=True)
            if a_tag:
                full_link = "https://www.gutenberg.org" + a_tag["href"]
                book_links.append(full_link)

        book_links = list(set(book_links))
        print(f"Found {len(book_links)} books for {author_name}.")

        count = 0
        for book_url in book_links:
            book_id = book_url.split("/")[-1]
            filename = os.path.join(author_dir, f"{book_id}.txt")

            if os.path.exists(filename):
                print(f"Skipping {book_id} (already downloaded)")
                continue

            txt_url = get_txt_link(book_url)

            if txt_url:
                try:
                    print(f"Downloading Book {book_id}...", end="")
                    r = requests.get(txt_url, headers=HEADERS)

                    with open(filename, "w", encoding="utf-8") as f:
                        f.write(r.text)
                    print(" Done.")
                    count += 1
                except Exception as e:
                    print(f" Failed: {e}")
            else:
                print(f"No text file found for {book_id}")

            time.sleep(1)


if __name__ == "__main__":
    main()
