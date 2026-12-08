from resiliparse.parse.html import HTMLTree
from resiliparse.extract import html2text
from fastwarc import ArchiveIterator, WarcRecordType
from pathlib import Path

def run_extract_text_from_html_bytes(html_bytes: bytes) -> str | None:
    html_tree = HTMLTree.parse_from_bytes(html_bytes, encoding="utf-8")
    return html2text.extract_plain_text(html_tree)


def process_warc():
    count = 1
    for record in ArchiveIterator("cs336_data/CC-MAIN-20261106121738-20261106151738-00000.warc.gz", record_types=WarcRecordType.response):
        if count == 0: break
        print(record.record_id)
        doc_body = record.reader.read()
        text = run_extract_text_from_html_bytes(doc_body)
        print(text)
        count-=1

def process_wet():
    count = 1
    for record in ArchiveIterator("cs336_data/CC-MAIN-20261005105623-20261005135623-00000.warc.wet.gz", record_types=WarcRecordType.conversion):
        if count == 0: break
        print(record)
        print(record.record_id)
        doc_body = record.reader.read()
        text = run_extract_text_from_html_bytes(doc_body)
        print(text)
        count-=1

if __name__=="__main__":
    # process_warc()
    process_wet()
