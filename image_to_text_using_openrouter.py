import base64
import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# OpenRouter API configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "qwen/qwen2.5-vl-72b-instruct"


# ---------------------------------------------------------
# Convert local image to Base64
# ---------------------------------------------------------
def image_to_base64(image_path):
    """Converts a local image to a base64 encoded string."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


# ---------------------------------------------------------
# Extract text from image via URL using OpenRouter
# ---------------------------------------------------------
def image_to_text_from_url(image_url):
    """Downloads image from URL and extracts text using Qwen2.5-VL via OpenRouter."""
    img_bytes = requests.get(image_url).content
    image_base64 = base64.b64encode(img_bytes).decode("utf-8")

    return image_to_text_from_base64(image_base64)


# ---------------------------------------------------------
# Extract text from image using Base64 via OpenRouter
# ---------------------------------------------------------
def image_to_text_from_base64(image_base64):
    """Extracts text using a base64 encoded image via OpenRouter."""

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/your-repo",  # Optional, for OpenRouter rankings
    }

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Extract ALL text from this image, preserving order and completeness. Do NOT miss any words, headings, lists, faint text, or text near edges. Maintain the original reading order."
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{image_base64}"
                        }
                    }
                ]
            }
        ]
    }

    response = requests.post(OPENROUTER_ENDPOINT, headers=headers, json=payload)
    response.raise_for_status()

    result = response.json()
    return result["choices"][0]["message"]["content"]


# ---------------------------------------------------------
# Example usage
# ---------------------------------------------------------
if __name__ == "__main__":

    # ---- Example 1: From URL ----
    # image_url = "https://www.shaip.com/wp-content/uploads/2020/10/Receipt-Dataset.jpg"
    # extracted_text = image_to_text_from_url(image_url)
    # print("Extracted Text from URL:\n", extracted_text)

    # ---- Example 2: From local image path ----
    local_image_path = "Receipt-Dataset.jpg"  # replace with real image path
    image_base64 = image_to_base64(local_image_path)

    print("\nExtracted Text from Base64:\n")
    extracted_text = image_to_text_from_base64(image_base64)
    print(extracted_text)

    # Save output
    output_file_path = "extracted_text.txt"
    with open(output_file_path, "w", encoding="utf-8") as text_file:
        text_file.write(extracted_text)
        text_file.write("\n")
