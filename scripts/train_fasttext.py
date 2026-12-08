from fastwarc import ArchiveIterator, WarcRecordType
from resiliparse.parse.html import HTMLTree
from resiliparse.extract import html2text
import fasttext
import random
from datasets import load_dataset

def run_extract_text_from_html_bytes(html_bytes: bytes) -> str | None:
    html_tree = HTMLTree.parse_from_bytes(html_bytes, encoding="utf-8")
    return html2text.extract_plain_text(html_tree)

def prepare_negative_samples(path: str):
    records = []
    for record in ArchiveIterator(path, record_types=WarcRecordType.conversion):
        records.append(run_extract_text_from_html_bytes(record.reader.read()))
    random.shuffle(records)
    samples = records[:10000]
    return samples

def prepare_sample_corpus(path: str):
    dataset = load_dataset("openwebtextSample")


def train(input: str):
    model = fasttext.train_supervised(input=input)
    model.save_model("quality_classifier.bin")

if __name__=="__main__":
    path = "cs336_data/CC-MAIN-20261005105623-20261005135623-00000.warc.wet.gz"
    negative_corpus = prepare_negative_samples(path)
    train("labeled_data.txt")
