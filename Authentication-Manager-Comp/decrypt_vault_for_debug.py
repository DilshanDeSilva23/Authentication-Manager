import sqlite3
import os
import logging
from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Hash import SHA512
import getpass


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


SALT = "authentication_manager"
KEY_LENGTH = 32
ITERATIONS = 1000000
NONCE_LENGTH = 16  
TAG_LENGTH = 16    

VAULT_DB_PATH = "vault.db"
UNENCRYPTED_DB_PATH = "vault_unencrypted.db"

def derive_key_from_password(password_str):
    
    try:
        key = PBKDF2(password_str, SALT, KEY_LENGTH, count=ITERATIONS, hmac_hash_module=SHA512)
        return key
    except Exception as e:
        logging.error(f"Error deriving key: {e}")
        raise

def decrypt_and_save_vault(key):
    
    if not os.path.exists(VAULT_DB_PATH):
        logging.error(f"Encrypted vault file '{VAULT_DB_PATH}' not found.")
        return False

    try:
        with open(VAULT_DB_PATH, "rb") as f:
            nonce = f.read(NONCE_LENGTH)
            tag = f.read(TAG_LENGTH)
            ciphertext = f.read()

        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        decrypted_sql_script_bytes = cipher.decrypt_and_verify(ciphertext, tag)
        decrypted_sql_script = decrypted_sql_script_bytes.decode('utf-8')
        logging.info("Vault decrypted successfully.")

        
        if os.path.exists(UNENCRYPTED_DB_PATH):
            os.remove(UNENCRYPTED_DB_PATH)
            logging.info(f"Removed existing '{UNENCRYPTED_DB_PATH}'.")

        conn_unencrypted = sqlite3.connect(UNENCRYPTED_DB_PATH)
        cursor_unencrypted = conn_unencrypted.cursor()
        cursor_unencrypted.executescript(decrypted_sql_script)
        conn_unencrypted.commit()
        conn_unencrypted.close()
        logging.info(f"Decrypted database saved to '{UNENCRYPTED_DB_PATH}'.")
        return True

    except ValueError as ve:
        
        logging.error(f"Decryption failed. This might be due to an incorrect password or corrupted vault file: {ve}")
        return False
    except Exception as e:
        logging.error(f"An error occurred during decryption or saving: {e}")
        return False

def main():
    logging.info("Debug Decryption Tool for Authentication Manager Vault")
    
    master_password = getpass.getpass("Enter Master Password: ")
    if not master_password:
        logging.warning("No password entered. Exiting.")
        return

    try:
        encryption_key = derive_key_from_password(master_password)
        logging.info("Encryption key derived.")
        
        if decrypt_and_save_vault(encryption_key):
            logging.info("Process completed successfully.")
        else:
            logging.error("Failed to decrypt and save the vault.")
            
    except Exception as e:
        
        logging.error(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main() 