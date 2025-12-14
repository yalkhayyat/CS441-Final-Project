import os
import re
import json
import random

INPUT_DIR = "scraped_books"
OUTPUT_FILE = "authors.json"
CHUNK_SIZE = 50
MAX_CHUNKS_PER_AUTHOR = 1400

AUTHOR_NAMES_TO_REMOVE = {
    "Shakespeare": ["Shakespeare", "William Shakespeare", "William"],
    "Poe": ["Poe", "Edgar Allan Poe", "Edgar", "Allan Poe"],
    "Dickinson": ["Dickinson", "Emily Dickinson", "Emily"],
    "Frost": ["Frost", "Robert Frost", "Robert"],
    "Whitman": ["Whitman", "Walt Whitman", "Walt"],
}


def clean_gutenberg_text(text):
    start_match = re.search(
        r"\*\*\* START OF (THE|THIS) PROJECT GUTENBERG EBOOK .*? \*\*\*",
        text,
        re.IGNORECASE,
    )
    end_match = re.search(
        r"\*\*\* END OF (THE|THIS) PROJECT GUTENBERG EBOOK .*? \*\*\*",
        text,
        re.IGNORECASE,
    )
    start_idx = start_match.end() if start_match else 0
    end_idx = end_match.start() if end_match else len(text)
    return text[start_idx:end_idx]


def remove_author_names(text, author_key):
    names = AUTHOR_NAMES_TO_REMOVE.get(author_key, [])
    cleaned_text = text
    for name in names:
        pattern = re.compile(re.escape(name), re.IGNORECASE)
        cleaned_text = pattern.sub("[AUTHOR]", cleaned_text)
    return cleaned_text


def chunk_text(text, size=100):
    words = text.split()
    chunks = []
    for i in range(0, len(words), size):
        chunk_words = words[i : i + size]
        if len(chunk_words) > size // 2:
            chunks.append(" ".join(chunk_words))
    return chunks


def main():
    full_dataset = {}

    for author_folder in os.listdir(INPUT_DIR):
        author_path = os.path.join(INPUT_DIR, author_folder)

        if (
            not os.path.isdir(author_path)
            or author_folder not in AUTHOR_NAMES_TO_REMOVE
        ):
            continue

        print(f"Processing {author_folder}...")
        all_chunks = []

        for filename in os.listdir(author_path):
            if not filename.endswith(".txt"):
                continue

            try:
                with open(
                    os.path.join(author_path, filename), "r", encoding="utf-8"
                ) as f:
                    raw_text = f.read()

                text_content = clean_gutenberg_text(raw_text)
                text_content = remove_author_names(text_content, author_folder)
                file_chunks = chunk_text(text_content, CHUNK_SIZE)
                all_chunks.extend(file_chunks)

            except Exception as e:
                print(f"  Skipping {filename}: {e}")

        random.shuffle(all_chunks)

        if len(all_chunks) > MAX_CHUNKS_PER_AUTHOR:
            all_chunks = all_chunks[:MAX_CHUNKS_PER_AUTHOR]

        full_dataset[author_folder] = all_chunks
        print(f"  - Final count: {len(all_chunks)} chunks")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(full_dataset, f, indent=4)
    print(f"\nSaved full dataset to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
