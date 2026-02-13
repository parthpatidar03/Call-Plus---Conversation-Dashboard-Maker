"""
Generate a test audio file using Google Text-to-Speech
This creates a sample customer service call for testing
"""

from gtts import gTTS
import os
from pydub import AudioSegment

# Sample conversation
conversation = [
    ("Agent", "Hello, thank you for calling customer support. How may I help you today?"),
    ("Customer", "Hi, I'm having trouble with my recent order. It hasn't arrived yet."),
    ("Agent", "I'm sorry to hear that. Let me check that for you. Can you provide your order number?"),
    ("Customer", "Yes, it's order number 1 2 3 4 5 6."),
    ("Agent", "Thank you. I see your order was shipped on February 10th. It should arrive by tomorrow."),
    ("Customer", "Okay, that's good to know. Thank you for your help!"),
    ("Agent", "You're welcome! Is there anything else I can assist you with today?"),
    ("Customer", "No, that's all. Thank you!"),
    ("Agent", "Have a great day! Goodbye."),
]

print("Generating test audio file...")

# Create temporary audio files for each line
temp_files = []
for i, (speaker, text) in enumerate(conversation):
    tts = gTTS(text=text, lang='en', slow=False)
    temp_file = f"temp_{i}.mp3"
    tts.save(temp_file)
    temp_files.append(temp_file)
    print(f"✓ Generated line {i+1}/{len(conversation)}")

# Combine all audio files
print("\nCombining audio segments...")
combined = AudioSegment.empty()

for temp_file in temp_files:
    audio = AudioSegment.from_mp3(temp_file)
    combined += audio
    combined += AudioSegment.silent(duration=500)  # 0.5 sec pause between lines

# Export final file
output_file = "sample_call.mp3"
combined.export(output_file, format="mp3")

# Clean up temp files
for temp_file in temp_files:
    os.remove(temp_file)

print(f"\n✅ Audio file created: {output_file}")
print(f"Duration: {len(combined)/1000:.1f} seconds")
print("\nYou can now upload this file to test the application!")
