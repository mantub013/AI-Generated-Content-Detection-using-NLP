import os
import csv

MESSY_HUMAN_SAMPLES = [
    # User's example
    "bro yesterday was honestly so tiring 😭 i thought i’d finish my assignment in like 2 hours but it literally took the whole night. and the worst part is after completing everything i realized i uploaded the wrong file 💀 also my sleep schedule is completely ruined now. i slept at around 4:30 and still had to wake up early for class. somehow survived the day with coffee lol btw are you coming tomorrow or not? if yes then message me before leaving because i might be late again",
    
    # Casual/Slang samples
    "yo wats up... rly sorry i missed ur call earlier. was totally zonked after work. lets catch up tmrw if u free? peace.",
    "lmao did u see that video? i'm actually dead. like how does that even happen?? 💀",
    "Honestly idk what to do about the situation. Its just so frustrating when ppl don't listen. i'm literally gonna lose it if they ask one more time.",
    "the weather is so mid today. was hoping for sun but its just gray everywhere. typical monday vibes i guess.",
    "can someone pls tell me why the line at starbucks is always 10 miles long at 8am? like we all have jobs to get to lol.",
    "I'm so hyped for the concert next week! already picked out my outfit. its gonna be epic.",
    "wait did i forget to lock the door?? omfg i have to go back. brb.",
    "just saw a cat wearing a little sweater and it made my whole week. 10/10 would recommend.",
    "u guys coming to the party or what? don't be boring.",
    "I'm rly struggling with this math homework... its like they're speaking a different language. help??",
    
    # Typos/Messy samples
    "i dont realy know how this works but im gona try anyway. hope it dont break lol.",
    "teh quick brown fox jumped over the lazzy dog. wait i spelled that wrong. typical me.",
    "sry im late!! traffic was insane as usual. i'll be there in 5.",
    "Does anyone know if the store is open still? google says yes but i dont trust it.",
    "im so hungry i could eat a horse. literalyl. what we havin for dinner?",
    "just finished the book and wow... i have no words. the ending was so unexpected.",
    "happy bday!!! hope u have a great day filled with cake and stuff. u deserve it!",
    "i'm so tired i can't even think straight. need a nap asap.",
    "Why is it so cold in here??? i'm freezing.",
    "idk if i should go out tonight. im kinda feelin lazy. what do u think?"
]

def append_messy_data():
    dataset_path = os.path.join(os.path.dirname(__file__), "dataset_hc3.csv")
    
    if not os.path.exists(dataset_path):
        print("❌ Dataset not found. Please restore it first.")
        return

    print(f"📊 Adding {len(MESSY_HUMAN_SAMPLES)} messy human samples to {dataset_path}...")
    
    try:
        with open(dataset_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            for sample in MESSY_HUMAN_SAMPLES:
                writer.writerow([sample, 0]) # Label 0 = Human
        
        print("✅ Messy data successfully appended.")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    append_messy_data()
