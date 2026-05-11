# local-llm-ocr-ollama

Image-to-text extraction with vision-capable language models. Two interchangeable backends are provided:

- **Local** — `image_to_text_using_ollama.py`, using [Ollama](https://ollama.com/) for fully offline inference.
- **Cloud** — `image_to_text_using_openrouter.py`, using the [OpenRouter](https://openrouter.ai/) API to reach hosted vision models.

Both modules accept a local file path or a remote image URL, encode the image as base64, prompt a vision model to extract text, and return the model's response as a string.

## Why an LLM for OCR

Vision language models often outperform traditional OCR engines on noisy scans, small or faint text, mixed layouts, and short handwritten passages, because they reason about context rather than purely matching glyph shapes. The trade-offs are model size, latency, and — for the cloud path — cost and data-handling considerations.

## Project layout

| File | Purpose |
|------|---------|
| `image_to_text_using_ollama.py` | Calls a local Ollama model via the `ollama` Python client. |
| `image_to_text_using_openrouter.py` | Calls an OpenRouter vision model over HTTPS using `requests`. |
| `pyproject.toml` | Project metadata, dependencies, and build configuration. |

Each module exposes the same three helpers:

| Function | Description |
|----------|-------------|
| `image_to_base64(image_path)` | Read a local image file and return its base64 string. |
| `image_to_text_from_base64(image_base64)` | Send a base64 image to the configured model and return the extracted text. |
| `image_to_text_from_url(image_url)` | Download an image, base64-encode it, then call `image_to_text_from_base64`. |

## Requirements

- **Python 3.12 or newer** (declared in `pyproject.toml`).
- **Ollama** running locally if you intend to use the offline backend. Install from [ollama.com/download](https://ollama.com/download) and pull a vision-capable model that matches the value passed to `ollama.chat(model=...)` in `image_to_text_using_ollama.py`.
- **OpenRouter API key** if you intend to use the cloud backend. Create an account at [openrouter.ai](https://openrouter.ai/) and generate a key.

## Installation

The project is configured for setuptools and is installable from `pyproject.toml`. The recommended workflow is [`uv`](https://docs.astral.sh/uv/), which manages the virtual environment and lockfile automatically.

### Option 1 — uv (recommended)

From the repository root:

```bash
uv sync
```

What this does:

- Creates a project-local `.venv/` if one does not already exist.
- Resolves the dependencies declared in `pyproject.toml`.
- Installs them into `.venv/`.
- Writes (or refreshes) `uv.lock` so the environment is reproducible.

Run any project script through `uv run`, which keeps the environment up to date before executing:

```bash
uv run python image_to_text_using_ollama.py
uv run python image_to_text_using_openrouter.py
```

If you prefer to activate the environment explicitly:

```bash
source .venv/bin/activate    # macOS / Linux
.venv\Scripts\activate       # Windows
```

To install this project itself as a package alongside its dependencies (useful when importing the modules from other code):

```bash
uv pip install -e .
```

### Option 2 — pip with a venv

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Editable mode (`-e`) is recommended while developing so edits to the `.py` files are picked up without reinstalling. Drop the `-e` for a regular install.

### Option 3 — pip without installing the project

If you only want the third-party dependencies on the path and intend to run the scripts directly:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r <(python -c "import tomllib,sys; print('\n'.join(tomllib.load(open('pyproject.toml','rb'))['project']['dependencies']))")
```

`uv` users can do the same with `uv pip install -r pyproject.toml`.

## Configuration

### OpenRouter

Create a `.env` file in the working directory (or otherwise export the variable in your shell):

```env
OPENROUTER_API_KEY=sk-or-v1-...
```

`image_to_text_using_openrouter.py` loads this through `python-dotenv` on import. The model is selected by the `MODEL` constant at the top of the file (default: `qwen/qwen2.5-vl-72b-instruct`); replace it with any vision-capable model available to your OpenRouter account. The `HTTP-Referer` header in the request is optional and can be edited to reflect your application URL for OpenRouter analytics.

### Ollama

Start the Ollama service and pull at least one vision-capable model. Then update the `model=` argument inside `ollama.chat(...)` in `image_to_text_using_ollama.py` to match the model you have available locally.

## Usage

### Run the bundled examples

Each module includes an `if __name__ == "__main__":` block that:

1. Reads a local image at `Receipt-Dataset.jpg` (replace with your own path).
2. Encodes it to base64.
3. Calls the model and prints the extracted text.
4. Writes the result to `extracted_text.txt`.

```bash
uv run python image_to_text_using_ollama.py
uv run python image_to_text_using_openrouter.py
```

### Import as a library

```python
from image_to_text_using_ollama import (
    image_to_base64,
    image_to_text_from_base64,
    image_to_text_from_url,
)

text = image_to_text_from_base64(image_to_base64("scan.png"))
# text = image_to_text_from_url("https://example.com/page.jpg")
```

The OpenRouter module exposes the same names and is imported the same way.

### A note on image MIME types

The OpenRouter request currently encodes images as `data:image/jpeg;base64,...`. If your input is not JPEG (for example PNG), either convert it before sending or update the data URL prefix in `image_to_text_using_openrouter.py` to match the actual format.

## Limitations and intended use

These scripts are intentionally minimal and meant as a starting point:

- URL downloads use `requests.get` without timeouts, size limits, or content-type validation.
- There is no retry logic, structured error handling, or response schema enforcement.
- Output is whatever the model returns, including any preamble or formatting it chooses.

For production use you should add appropriate networking safeguards, validate model outputs, and consider rate limiting and caching.

## Contributing

Pull requests are welcome. Useful directions include:

- A command-line interface for ad-hoc extraction.
- Batch processing across a directory of images.
- Structured JSON output via a constrained prompt or post-processing.
- Hardening the URL-fetch path (timeouts, max size, content-type checks).
- Benchmarks comparing local and hosted models on representative inputs.

## License

MIT License — free for personal and commercial use.
