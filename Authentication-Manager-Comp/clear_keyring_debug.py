import keyring
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

SERVICE_NAME = "authentication_manager"
KEY_USERNAME = "key"

def clear_keyring_entry():
    
    try:
        
        current_key = keyring.get_password(SERVICE_NAME, KEY_USERNAME)
        if current_key is None:
            logging.info(f"No key found in keyring for service='{SERVICE_NAME}', username='{KEY_USERNAME}'. Nothing to clear.")
            return True

        keyring.delete_password(SERVICE_NAME, KEY_USERNAME)
        logging.info(f"Successfully cleared key from keyring for service='{SERVICE_NAME}', username='{KEY_USERNAME}'.")
        
        if keyring.get_password(SERVICE_NAME, KEY_USERNAME) is None:
            logging.info("Verification: Key successfully deleted.")
        else:
            logging.warning("Verification: Key still exists after deletion attempt.")
        return True
    except keyring.errors.NoKeyringError:
        logging.error("No keyring backend found. Please ensure you have a keyring backend installed (e.g., SecretService, Windows Credential Manager, macOS Keychain).")
        return False
    except Exception as e:
        logging.error(f"An error occurred while trying to clear the keyring entry: {e}")
        return False

def main():
    logging.info(f"Attempting to clear keyring entry for service='{SERVICE_NAME}', username='{KEY_USERNAME}'...")
    if clear_keyring_entry():
        logging.info("Keyring clearing process finished.")
    else:
        logging.error("Keyring clearing process failed.")

if __name__ == "__main__":
    main() 