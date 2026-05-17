"""
Download and prepare the HC3 dataset for training.
Source: https://huggingface.co/datasets/Hello-SimpleAI/HC3
"""
import os
import csv
from datasets import load_dataset

def download_and_save():
    print("🚀 Re-downloading HC3 dataset from Hugging Face...")
    try:
        # Load the 'all' subset
        ds = load_dataset("Hello-SimpleAI/HC3", "all", trust_remote_code=True)
        
        texts_labels = []
        
        print("📊 Processing dataset...")
        for item in ds['train']:
            for h_ans in item['human_answers']:
                if h_ans.strip():
                    texts_labels.append({'text': h_ans.strip(), 'label': 0})
            for c_ans in item['chatgpt_answers']:
                if c_ans.strip():
                    texts_labels.append({'text': c_ans.strip(), 'label': 1})
        
        # Ensure dataset folder exists
        os.makedirs(os.path.join(os.path.dirname(__file__), "..", "dataset"), exist_ok=True)
        output_path = os.path.join(os.path.dirname(__file__), "..", "dataset", "dataset_hc3.csv")
        
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["text", "label"])
            writer.writeheader()
            writer.writerows(texts_labels)
            
        print(f"✅ Successfully saved {len(texts_labels)} samples to {output_path}")
        return output_path

    except Exception as e:
        print(f"❌ Error downloading dataset: {e}")
        return None

if __name__ == "__main__":
    download_and_save()
