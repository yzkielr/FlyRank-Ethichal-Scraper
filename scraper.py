import time
import json
import logging
from datetime import datetime
import requests
from bs4 import BeautifulSoup

# 1. Konfigurasi Logging agar proses terpantau dengan rapi di terminal
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

# 2. Pengaturan Header & Etika Bot
BASE_URL = "https://books.toscrape.com"  # Ganti dengan URL situs latihan dari FlyRank jika ada
USER_AGENT = "FlyRankBot/1.0 (Internship Project; contact: email@kamu.com)"
DELAY_SECONDS = 1.5  # Jeda antar request agar tidak membebani server


def fetch_page(url: str) -> str:
    """
    FUNGSI 1: FETCH
    Mengambil konten HTML dari URL dengan aman menggunakan penanganan error.
    """
    headers = {"User-Agent": USER_AGENT}
    try:
        logging.info(f"Fetching: {url}")
        response = requests.get(url, headers=headers, timeout=10)
        
        # Memicu error jika status code bukan 200 (misal 404 atau 500)
        response.raise_for_status()
        return response.text
        
    except requests.exceptions.HTTPError as http_err:
        logging.error(f"HTTP Error occurred: {http_err} for URL: {url}")
    except requests.exceptions.ConnectionError as conn_err:
        logging.error(f"Connection Error: {conn_err}")
    except requests.exceptions.Timeout as timeout_err:
        logging.error(f"Timeout Error: {timeout_err}")
    except requests.exceptions.RequestException as req_err:
        logging.error(f"An error occurred: {req_err}")
    
    return ""


def clean_text(text: str) -> str:
    """
    FUNGSI 2: CLEAN
    Membersihkan teks kotor dari spasi berlebih, baris baru, dan karakter aneh.
    """
    if not text:
        return ""
    # Menghapus spasi di ujung, mengganti baris baru, dan merampingkan whitespace
    return " ".join(text.strip().split())


def parse_and_extract(html: str, source_url: str) -> list:
    """
    FUNGSI 3 & 4: PARSE & EXTRACT
    Membaca HTML dan mengekstrak elemen spesifik secara konsisten.
    (Contoh ekstraksi di bawah menggunakan struktur situs latihan populer: books.toscrape.com)
    """
    if not html:
        return []
    
    soup = BeautifulSoup(html, "html.parser")
    records = []
    
    # Mencari semua elemen artikel buku di halaman
    books = soup.find_all("article", class_="product_pod")
    
    for book in books:
        try:
            # Ekstraksi field penting
            raw_title = book.h3.a["title"]
            raw_price = book.find("p", class_="price_color").text
            
            # Cleaning data langsung
            title = clean_text(raw_title)
            price = clean_text(raw_price)
            
            # Membuat record terstruktur yang RAG-Ready
            record = {
                "source_url": source_url,
                "scraped_at": datetime.utcnow().isoformat() + "Z",
                "title": title,
                "content": f"The book titled '{title}' is available at the price of {price}.",
                "metadata": {
                    "price": price,
                    "category": "Practice Book"
                }
            }
            records.append(record)
            
        except Exception as e:
            logging.warning(f"Failed to extract item details: {e}")
            continue
            
    return records


def save_to_jsonl(records: list, filename: str = "corpus.jsonl"):
    """
    FUNGSI 5: STRUCTURE & SAVE
    Menyimpan data ke format JSON Lines (.jsonl) yang sangat cocok untuk data RAG.
    """
    if not records:
        logging.warning("No records to save.")
        return
        
    try:
        with open(filename, "a", encoding="utf-8") as f:
            for record in records:
                # Menulis setiap dict menjadi satu baris string JSON yang valid
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        logging.info(f"Successfully saved {len(records)} records to {filename}")
    except IOError as e:
        logging.error(f"Failed to save file: {e}")


def main():
    """
    ORCHESTRATOR
    Mengatur alur jalannya scraper dari awal hingga akhir.
    """
    logging.info("Starting FlyRank Ethical Scraper...")
    
    # Kita akan mensimulasikan scraping 3 halaman pertama
    for page_num in range(1, 4):
        target_url = f"{BASE_URL}/catalogue/page-{page_num}.html"
        
        # 1. Fetch
        html_content = fetch_page(target_url)
        
        # 2. Parse & Extract & Clean
        extracted_data = parse_and_extract(html_content, target_url)
        
        # 3. Structure & Save
        save_to_jsonl(extracted_data)
        
        # 4. Rate Limiting (Etika Bot)
        logging.info(f"Sleeping for {DELAY_SECONDS} seconds to respect the server...")
        time.sleep(DELAY_SECONDS)
        
    logging.info("Scraping task completed successfully!")


if __name__ == "__main__":
    main()