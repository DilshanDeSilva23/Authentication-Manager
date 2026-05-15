# Authentication Manager

A desktop application for managing passwords and TOTP (Time-based One-Time Password) secrets.

## Features

*   Securely store passwords and TOTP secrets.
*   Encrypted vault using AES-GCM.
*   Key derivation using PBKDF2 with SHA512.
*   Integration with system keyring for storing the master key.
*   User-friendly interface built with PySide6.
*   QR code scanning for adding TOTP secrets.

## Setup and Installation

1.  **Navigate to the project directory:**
    ```bash
    cd authentication-manager/
    ```

2.  **Create a virtual environment:**
    ```bash
    python -m venv .venv
    ```

3.  **Activate the virtual environment:**
    *   On macOS and Linux:
        ```bash
        source .venv/bin/activate
        ```
    *   On Windows (Command Prompt/PowerShell):
        ```bat
        .\.venv\Scripts\activate
        ```

4.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    The `requirements.txt` file includes:
    *   `PySide6>=6.4.0`
    *   `qt-material>=2.14`
    *   `pycryptodome>=3.15.0`
    *   `keyring>=23.8.2`
    *   `pyotp>=2.8.0`
    *   `qrcode>=7.4.2`
    *   `opencv-python>=4.7.0`

## How to Run

Run the application using the following command from the project's root directory (`authentication-manager`):

```bash
python main.py
```

## Development Notes

*   The main application logic is in `main.py`.
*   UI components are located in the `ui/` directory.
*   Password and vault management is handled by `password_manager.py`.
*   The encrypted vault is stored in `vault.db`.

## Debugging Utilities

*   `clear_keyring_debug.py`: A script to clear the stored master key from the system keyring (for testing unlock page).
*   `decrypt_vault_for_debug.py`: A script to decrypt `vault.db` and duplicate the db to `vault_unencrypted.db` (for inspecting the database manually).