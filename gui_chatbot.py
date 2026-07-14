import tkinter as tk
from tkinter import messagebox, filedialog
import random
import json
import os

DATA_FILE = "word_memory.json"

def clean_word(word):
    """Normalizes string inputs to make vocabulary mapping clean and case-insensitive."""
    return word.strip().lower()

class WordLearningChatbotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PyBot: QWERTY Word Trainer")
        self.root.geometry("500x600") # Expanded height slightly to cleanly fit the new button
        self.root.configure(bg="#1e1e2e")
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.matrix = self.load_memory()
        self.last_generated_transitions = []
        
        self.create_widgets()
        
    def load_memory(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def save_memory(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.matrix, f, indent=4)

    def create_widgets(self):
        # Text display area for chat logs
        self.chat_display = tk.Text(self.root, bg="#252538", fg="#cdd6f4", font=("Courier New", 11), wrap=tk.WORD, state=tk.DISABLED, relief=tk.FLAT)
        self.chat_display.pack(padx=15, pady=15, fill=tk.BOTH, expand=True)
        
        # Training button configuration frame
        self.feedback_frame = tk.Frame(self.root, bg="#1e1e2e")
        self.feedback_frame.pack(fill=tk.X, padx=15, pady=5)
        
        self.reward_btn = tk.Button(self.feedback_frame, text="👍 Reward Last Sequence (+1.0)", bg="#a6e3a1", fg="#11111b", 
                                    font=("Courier New", 10, "bold"), relief=tk.FLAT, command=self.reward_sequence, state=tk.DISABLED)
        self.reward_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5), ipady=5)
        
        self.punish_btn = tk.Button(self.feedback_frame, text="👎 Punish Last Sequence (-0.5)", bg="#f38ba8", fg="#11111b", 
                                    font=("Courier New", 10, "bold"), relief=tk.FLAT, command=self.punish_sequence, state=tk.DISABLED)
        self.punish_btn.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0), ipady=5)

        # NEW AUTO-TRAINING TRIGGER PANEL
        self.auto_frame = tk.Frame(self.root, bg="#1e1e2e")
        self.auto_frame.pack(fill=tk.X, padx=15, pady=5)
        
        self.train_file_btn = tk.Button(self.auto_frame, text="🚀 AUTO-TRAIN FROM TEXT FILE (.TXT)", bg="#cba6f7", fg="#11111b",
                                        font=("Courier New", 10, "bold"), relief=tk.FLAT, command=self.bulk_train_from_file)
        self.train_file_btn.pack(fill=tk.X, expand=True, ipady=6)

        # Input submission frame
        self.input_frame = tk.Frame(self.root, bg="#1e1e2e")
        self.input_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.entry_field = tk.Entry(self.input_frame, bg="#313244", fg="#cdd6f4", font=("Courier New", 12), insertbackground="white", relief=tk.FLAT)
        self.entry_field.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        self.entry_field.bind("<Return>", lambda event: self.send_message())
        
        self.send_btn = tk.Button(self.input_frame, text="Generate", bg="#89b4fa", fg="#11111b", font=("Courier New", 10, "bold"), relief=tk.FLAT, command=self.send_message)
        self.send_btn.pack(side=tk.RIGHT, padx=(10, 0), ipady=4, ipadx=10)
        
        # Display live vocabulary node counts right inside the system greeting
        vocab_size = len(self.matrix)
        self.append_to_chat(f"🤖 PyBot: Smart Word-level GUI Online. Current Vocabulary: {vocab_size} words.\nLive repetition loops are suppressed. Press the purple button to upload text!\n\n")

    def append_to_chat(self, text):
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, text)
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)

    def initialize_word_in_matrix(self, word):
        if word not in self.matrix:
            self.matrix[word] = {}
            for known_word in self.matrix.keys():
                self.matrix[word][known_word] = 1.0
                if word != known_word:
                    self.matrix[known_word][word] = 1.0

    def bulk_train_from_file(self):
        """Asks user for a text file and runs an automated linear training pass over all words."""
        file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
        if not file_path:
            return
            
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
                
            # Convert raw text layout directly into standardized words
            tokens = [clean_word(w) for w in content.split() if clean_word(w)]
            
            if not tokens:
                messagebox.showwarning("Auto-Trainer", "The selected file did not contain any valid text data.")
                return
                
            self.append_to_chat(f"⚡ Processing data... Training model on {len(tokens)} word tokens...\n")
            self.root.update_idletasks()
            
            # Linear training loop linking word transitions step-by-step
            for i, word in enumerate(tokens):
                self.initialize_word_in_matrix(word)
                if i > 0:
                    prev_word = tokens[i-1]
                    # Strengthen transition path directly with +0.5 weight boosts
                    self.matrix[prev_word][word] = self.matrix[prev_word].get(word, 1.0) + 0.5
            
            self.save_memory()
            self.append_to_chat(f"⭐ Success! Auto-training complete. Total Vocabulary is now {len(self.matrix)} words!\n\n")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to parse text file properly:\n{str(e)}")

    def send_message(self):
        user_text = self.entry_field.get()
        if not user_text.strip():
            return
            
        self.append_to_chat(f"Seed: {user_text}\n")
        self.entry_field.delete(0, tk.END)
        
        input_words = [clean_word(w) for w in user_text.split(" ") if clean_word(w)]
        if not input_words:
            return

        for i, word in enumerate(input_words):
            self.initialize_word_in_matrix(word)
            if i > 0:
                prev_word = input_words[i-1]
                self.matrix[prev_word][word] = self.matrix[prev_word].get(word, 1.0) + 0.5

        self.last_generated_transitions = []
        current_word = input_words[-1]
        generated_output = []
        recent_words = []

        for _ in range(15):
            choices_dict = self.matrix.get(current_word, {})
            if not choices_dict:
                break
                
            population = list(choices_dict.keys())
            weights = []
            
            for word in population:
                base_weight = choices_dict[word]
                penalty = 1.0
                
                if len(recent_words) > 0 and recent_words[-1] == word:
                    penalty = 0.02  
                elif word in recent_words:
                    penalty = 0.25  
                    
                weights.append(max(0.01, base_weight * penalty))
            
            next_word = random.choices(population, weights=weights, k=1)[0]
            
            self.last_generated_transitions.append((current_word, next_word))
            generated_output.append(next_word)
            
            recent_words.append(next_word)
            if len(recent_words) > 4:  
                recent_words.pop(0)
                
            current_word = next_word
            
        bot_reply = " ".join(generated_output)
        self.append_to_chat(f"AI: {bot_reply}\n\n")
        
        if self.last_generated_transitions:
            self.reward_btn.config(state=tk.NORMAL)
            self.punish_btn.config(state=tk.NORMAL)

    def reward_sequence(self):
        for state, action in self.last_generated_transitions:
            if state in self.matrix and action in self.matrix[state]:
                curr_w = self.matrix[state][action]
                self.matrix[state][action] = min(50.0, curr_w + 1.0)
            
        self.append_to_chat("⭐ System: Entire word sequence rewarded (+1.0 to transition weights)!\n\n")
        self.save_memory()
        self.disable_training_buttons()

    def punish_sequence(self):
        for state, action in self.last_generated_transitions:
            if state in self.matrix and action in self.matrix[state]:
                curr_w = self.matrix[state][action]
                self.matrix[state][action] = max(0.1, curr_w - 0.5)
            
        self.append_to_chat("⚠️ System: Entire word sequence punished (-0.5 from transition weights).\n\n")
        self.save_memory()
        self.disable_training_buttons()

    def disable_training_buttons(self):
        self.reward_btn.config(state=tk.DISABLED)
        self.punish_btn.config(state=tk.DISABLED)

    def on_close(self):
        self.save_memory()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = WordLearningChatbotGUI(root)
    root.mainloop()
