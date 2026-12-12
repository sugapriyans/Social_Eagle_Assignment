
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

# Step 1: Select the Hugging Face model
model_name = "distilbert/distilgpt2"

# Step 2: Select GPU or CPU
device = "cuda" if torch.cuda.is_available() else "cpu"
print("Using device:", device)

# Step 3: Load tokenizer
print("\nLoading tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Step 4: Load the pretrained language model
print("Loading DistilGPT-2...")
model = AutoModelForCausalLM.from_pretrained(model_name)

# Step 5: Move model to GPU
model = model.to(device)

print("Model loaded successfully!")
print("Model device:", next(model.parameters()).device)

# Step 6: Get input from user
user_input = input("\nEnter your text: ")

# Step 7: Tokenize the input text
inputs = tokenizer(
    user_input,
    return_tensors="pt"
)

# Step 8: Move input tensors to GPU
inputs = {
    key: value.to(device)
    for key, value in inputs.items()
}

# Step 9: Generate text
print("\nGenerating text...")

with torch.no_grad():
    outputs = model.generate(
        **inputs,
        max_new_tokens=50,
        do_sample=True,
        temperature=0.7,
        pad_token_id=tokenizer.eos_token_id
    )

# Step 10: Decode generated token IDs
generated_text = tokenizer.decode(
    outputs[0],
    skip_special_tokens=True
)

# Step 11: Display generated text
print("\nGenerated Text:")
print(generated_text)
