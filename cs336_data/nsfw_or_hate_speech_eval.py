from fastwarc import ArchiveIterator, WarcRecordType
from resiliparse.parse.html import HTMLTree
from resiliparse.extract import html2text
import multiprocessing
import datetime
import fasttext

hate_model = fasttext.load_model("cs336_data/classifier/jigsaw_fasttext_bigrams_hatespeech_final.bin")
nsfw_model = fasttext.load_model("cs336_data/classifier/jigsaw_fasttext_bigrams_nsfw_final.bin")

def run_extract_text_from_html_bytes(html_bytes: bytes) -> str | None:
    html_tree = HTMLTree.parse_from_bytes(html_bytes, encoding="utf-8")
    return html2text.extract_plain_text(html_tree)

def run_classification(type: str, record: str) -> bool:
    if type == "hate":
        score = hate_model.predict(record)
        return score[1][0] > 0.5
    else:
        score = nsfw_model.predict(record)
        return score[1][0] > 0.5

if __name__=="__main__":
    records = []
    for record in ArchiveIterator("cs336_data/CC-MAIN-20261005105623-20261005135623-00000.warc.wet.gz", record_types=WarcRecordType.conversion):
        doc_body = record.reader.read()
        text = run_extract_text_from_html_bytes(doc_body).replace("\n", " ")
        records.append(text)

    print(f"Total records: {len(records)}")
    start_time = datetime.datetime.now()
    print(f"Start time: {start_time}")
    with multiprocessing.Pool(processes=4) as pool:
        results = pool.map(run_classification, records)
    print(f"Multi Processing Elapsed time: {datetime.datetime.now() - start_time}")

    start_time = datetime.datetime.now()
    results = []
    print(f"Start time: {start_time}")
    for record in records:
        pred = run_classification("hate", record)
        results.append(pred)
    print(f"Iteration Elapsed time: {datetime.datetime.now() - start_time}")

    hate_count = 0
    for res in results:
        if res:
            hate_count += 1

    print(f"Hate speech count: {hate_count}, Non-hate speech count: {len(records) - hate_count}")


