# SDXL Prompt Forge

**Offline. Encrypted. Infinite.**

SDXL Prompt Forge is a unified, offline, cross-platform prompt generator designed for SDXL. It features strong encryption for your personal vault, rich categorization (Male Focus, Epic Scale), and compatibility with Linux and Android (Termux).

## Features

- **Offline First**: No network requests. Your data stays on your device.
- **Encrypted Vault**: All prompts and presets stored in AES-128/Argon2id encrypted `vault.enc`.
- **Rich Generation**:
    - **Male Intimacy Mode**: Focus on character emotion, body language, and non-explicit intimacy.
    - **Epic Scale Mode**: Generate vast landscapes, cosmic events, and cinematic lighting.
    - **30+ Default Entries per Category**: Thousands of combinations out of the box.
- **Tools**:
    - **Wildcard Export**: Generate `__category__` files for Automatic1111/ComfyUI.
    - **Dataset Helper**: Create caption sets for training LoRAs.
- **Interfaces**:
    - **CLI**: Fast, scriptable, robust.
    - **Web UI**: Local dashboard for easier management.

## Quick Start (Linux / Android Termux)

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Initialize Vault**
   ```bash
   python -m prompt_forge.main init
   ```
   Choose a strong passphrase.

3. **Seed Default Data**
   ```bash
   python -m prompt_forge.main seed
   ```
   Populates the vault with 300+ entries across 9 categories.

4. **Generate Prompts**
   ```bash
   python -m prompt_forge.main generate --count 5
   ```

5. **Launch Web UI**
   ```bash
   python -m prompt_forge.main web
   ```
   Open `http://localhost:8000` in your browser.

## Security Note

- The `vault.enc` file is encrypted. If you lose your passphrase, **data is unrecoverable**.
- Sync `vault.enc` between devices using Syncthing or similar tools. The app itself does not sync to the cloud.

## Project Structure

- `prompt_forge/`: Core source code.
- `prompt_forge/web/`: FastAPI Web UI.
- `tests/`: Automated unit tests.
- `wildcards/`: Exported wildflower files (created on demand).
