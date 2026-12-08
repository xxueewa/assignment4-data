from __future__ import annotations

import os
from typing import Any
from resiliparse.parse.html import HTMLTree
from resiliparse.extract import html2text
from concurrent.futures import ThreadPoolExecutor
import re

def run_extract_text_from_html_bytes(html_bytes: bytes) -> str | None:
    html_tree = HTMLTree.parse_from_bytes(html_bytes, encoding="utf-8")
    return html2text.extract_plain_text(html_tree)


def run_identify_language(text: str) -> tuple[Any, float]:
    """
    You can download the fastText language
    identification model lid.176.bin from https://fasttext.cc/docs/en/language-identification.html; it is also
    available at /shared-data/classifiers/lid.176.bin.
    English (“en”) and Chinese (“zh”)
    """
    import fasttext

    model = fasttext.load_model("/models/lid.176.bin")
    result = model.predict(text)
    raise result

def run_mask_emails(text: str) -> tuple[str, int]:
    import re
    MASK = '|||EMAIL_ADDRESS|||'
    pattern = r"\b\w+@\w+\.\w+"
    match = re.findall(pattern, text)
    print(match)
    for email in match:
        left_edge = text.index(email)
        right_edge = left_edge + len(email)
        text = text[:left_edge] + MASK + text[right_edge:]
    return (text, len(match))


def run_mask_phone_numbers(text: str) -> tuple[str, int]:
    print(f"original {text}")
    MASK = '|||PHONE_NUMBER|||'
    count = 0
    char_set = set(['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '(', ')', ' ', '-'])
    for idx in range(0, len(text)):
        if idx < len(text) and text[idx] in char_set and text[idx] != ' ' and text[idx] != '-':
            left = idx
            right = idx
            while right < len(text):
                if text[right] in char_set:
                    right += 1
                else:
                    break
            if text[right - 1] == ' ':
                right -= 1
            text = text[:left] + MASK + text[right:]
            count += 1

    print(f"modified{text}")
    return (text, count)


def run_mask_ips(text: str) -> tuple[str, int]:
    '''
    IPV4: 255.0.0.0
    IPV6: A-F1-9:{8}
    '''
    MASK = '|||IP_ADDRESS|||'
    _IPV4_OBJECT = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]\d|\d)"
    _IPV6_OBJECT = r"(?:[A-F]|[0-9])+"
    _IPV4 = re.compile(rf"(?<!\d)(?:{_IPV4_OBJECT}\.){{3}}{_IPV4_OBJECT}(?!\d)")
    _IPV6 = re.compile(rf"(?<!\d)(?:{_IPV6_OBJECT}\.){{7}}{_IPV6_OBJECT}(?!\d)")
    if is_valid_ipv4(text):
        result = _IPV4.finditer(text)
        count = 0
        for ele in result:
            text = text[:ele.start()] + MASK + text[ele.end():]
            count += 1
        return (text, count)
    else:
        result = _IPV6.finditer(text)
        count = 0
        for ele in result:
            text = text[:ele.start()] + MASK + text[ele.end():]
            count += 1
        return (text, count)


def is_valid_ipv4(text: str) -> bool:
    _IPV4_OBJECT = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]\d|\d)"
    _IPV4 = re.compile(rf"(?<!\d)(?:{_IPV4_OBJECT}\.){{3}}{_IPV4_OBJECT}(?!\d)")
    if _IPV4.match(text):
        return True
    return False

def run_classify_nsfw(text: str) -> tuple[Any, float]:
    """
    dolma-artifacts.org/.../jigsaw_fasttext_bigrams_nsfw_final.bin.
    """
    import fasttext
    model = fasttext.load_model("tests/models/jigsaw_fasttext_bigrams_nsfw_final.bin")
    score = model.predict(text)
    print(f"Score: {score[1][0]}")
    prediction = "nsfw" if score[1][0] > 0.5 else "non-nsfw"
    return prediction, score[1][0]


def run_classify_toxic_speech(text: str) -> tuple[Any, float]:
    import fasttext
    model = fasttext.load_model("tests/models/jigsaw_fasttext_bigrams_hatespeech_final.bin")
    score = model.predict(text)
    prediction = "toxic" if score[1][0] > 0.5 else "non-toxic"
    return prediction, score[1][0]


def run_classify_quality(text: str) -> tuple[Any, float]:
    raise NotImplementedError


def run_gopher_quality_filter(text: str) -> bool:
    word_list = text.split()
    if len(word_list) < 50 or len(word_list) > 100000:
        return False

    mean_word_length = sum(len(word) for word in word_list) / len(word_list)
    if mean_word_length < 3 or mean_word_length > 10:
        return False
    lines = text.split('\n')
    count_ellipsis = sum(1 if '...' in line else 0 for line in lines)
    if count_ellipsis / len(lines) > 0.3:
        return False
    count_words_nonalphabetis = sum(1 if not word.isalpha() else 0 for word in word_list)
    if count_words_nonalphabetis / len(word_list) > 0.8:
        return False

    return True

def run_exact_line_deduplication(
    input_files: list[os.PathLike], output_directory: os.PathLike
):
    def getfiles() -> list:
        files = []
        from pathlib import Path
        for file_path in input_files:
            path = Path(file_path)
            if path.exists() and path.is_file():
                files.append(tuple(path.name, path))
        return files

    def deduplicate(file) -> None:
        (name, path) = file
        with open(path, 'r', encoding='utf-8'):
            text = path.read()

        text = re.sub(r'\n+', ' ', text)
        sentences = re.split(r'(?<=[.!?])\s+', text)

        stripped_sentences = [s.strip() for s in sentences if s.strip()]
        visited = set()

        result = []
        for i in range(0, len(stripped_sentences)):
            key = hash(stripped_sentences[i])
            if key not in visited:
                result.append(stripped_sentences[i])

        concat_file_path = output_directory + name
        with open(concat_file_path, 'w', encoding='utf-8'):
            for line in result:
                concat_file_path.write(line + '\n')

    input_file_obj = getfiles()

    for file in input_file_obj:
        deduplicate(file)


def run_minhash_deduplication(
    input_files: list[os.PathLike],
    num_hashes: int,
    num_bands: int,
    ngrams: int,
    jaccard_threshold: float,
    output_directory: os.PathLike,
):
    raise NotImplementedError
