import os
import csv
import sys

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.preprocess import clean_text

def create_preprocessed_csv():
    input_path = os.path.join(os.path.dirname(__file__), "dataset_hc3.csv")
    output_path = os.path.join(os.path.dirname(__file__), "dataset_hc3_preprocessed.csv")
    
    if not os.path.exists(input_path):
        print(f"❌ Error: {input_path} not found.")
        return

    print("🛠️ Generating preprocessed dataset (First 5000 samples)...")
    try:
        with open(input_path, "r", encoding="utf-8") as f_in, \
             open(output_path, "w", newline="", encoding="utf-8") as f_out:
            
            reader = csv.DictReader(f_in)
            writer = csv.DictWriter(f_out, fieldnames=["raw_text", "preprocessed_text", "label"])
            writer.writeheader()
            
            count = 0
            for row in reader:
                raw = row['text']
                cleaned = clean_text(raw)
                writer.writerow({
                    "raw_text": raw,
                    "preprocessed_text": cleaned,
                    "label": row['label']
                })
                count += 1
                if count >= 5000:
                    break
        
        print(f"✅ Preprocessed samples saved to {output_path}")

    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    create_preprocessed_csv()
