from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Hash import SHA512

import os
import sqlite3
import keyring
import logging
import io
import json
import base64

VAULT_META_FILE = "vault.meta"



class PasswordManager:
    def __init__(self):
        self.__db = sqlite3.connect(":memory:")
        self.__init_schema()
        
        self.__key = keyring.get_password("authentication_manager", "key")
        if self.__key is not None:
            self.__key = self.__key.encode("charmap")
        self.__load()

    def __init_schema(self):
        
        cur = self.__db.cursor()
        try:
            cur.execute("DROP TABLE IF EXISTS passwords")
            cur.execute("DROP TABLE IF EXISTS totps")
            cur.execute("CREATE TABLE passwords(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, user_id TEXT, password TEXT, url TEXT)")
            cur.execute("CREATE TABLE totps(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, sec_key TEXT)")
            self.__db.commit()
        except sqlite3.Error as e:
            logging.error(f"Failed to initialize schema: {str(e)}")
            raise

    def __validate_schema(self, db):
        
        cur = db.cursor()
        
        try:
            res = cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND (name='passwords' OR name='totps')")
            tables = {row[0] for row in res.fetchall()}
            
            if not all(table in tables for table in ['passwords', 'totps']):
                raise ValueError("Missing required tables")
            

            res = cur.execute("PRAGMA table_info(passwords)")
            columns = {row[1]: row[2] for row in res.fetchall()}
            
            if not all(col in columns for col in ['id', 'name', 'user_id', 'password', 'url']):
                raise ValueError("Invalid passwords table schema")
            
            if columns['id'] != 'INTEGER':
                raise ValueError("Invalid id column type in passwords table")
            

            res = cur.execute("PRAGMA table_info(totps)")
            columns = {row[1]: row[2] for row in res.fetchall()}
            
            if not all(col in columns for col in ['id', 'name', 'sec_key']):
                raise ValueError("Invalid totps table schema")
            
            if columns['id'] != 'INTEGER':
                raise ValueError("Invalid id column type in totps table")
                
        except sqlite3.Error as e:
            raise ValueError(f"Schema validation failed: {str(e)}")

    def derive_key(self, password):
        self.__key = PBKDF2(password, "authentication_manager", 32, count=1000000, hmac_hash_module=SHA512)
        keyring.set_password("authentication_manager", "key", self.__key.decode("charmap"))
        if not self.__load():
            self.__key = None
            keyring.delete_password("authentication_manager", "key")
            return False
        self.__save()
        return True

    def has_vault(self):
        return os.path.exists("vault.db")

    def has_key(self):
        return self.__key is not None

    def list_passwords(self):
        cur = self.__db.cursor()
        res = cur.execute("SELECT * FROM passwords ORDER BY id")
        return res.fetchall()

    def get_password(self, id):
        cur = self.__db.cursor()
        res = cur.execute("SELECT * FROM passwords WHERE id = ?", [id])
        return res.fetchone()

    def set_password(self, id, user_id=None, password=None):
        cur = self.__db.cursor()
        cur.execute("UPDATE passwords SET user_id = ?, password = ? WHERE id = ?", [user_id, password, id])
        self.__db.commit()
        self.__save()

    def add_password(self, name: str, user_id: str, password: str, url: str = None):
        """
        Insert a new password record with name, user_id, password and optional url.
        """
        cur = self.__db.cursor()
        cur.execute(
            "INSERT INTO passwords (name, user_id, password, url) VALUES (?, ?, ?, ?)",
            [name, user_id, password, url]
        )
        self.__db.commit()
        self.__save()

    def list_totps(self):
        cur = self.__db.cursor()
        res = cur.execute("SELECT * FROM totps")
        return res.fetchall()

    def get_totp(self, id):
        cur = self.__db.cursor()
        res = cur.execute("SELECT * FROM totps WHERE id = ?", [id])
        return res.fetchone()

    def set_totp(self, id, sec_key):
        cur = self.__db.cursor()
        cur.execute("UPDATE totps SET sec_key = ? WHERE id = ?", [sec_key, id])
        self.__db.commit()
        self.__save()

    def add_totp(self, sec_key, name=None):
        cur = self.__db.cursor()
        cur.execute("INSERT INTO totps (name, sec_key) VALUES (?, ?)", [name, sec_key])
        self.__db.commit()
        self.__save()

    def delete_password(self, password_id):
        
        cur = self.__db.cursor()
        cur.execute("DELETE FROM passwords WHERE id = ?", [password_id])
        self.__db.commit()
        self.__save()

    def update_password(self, id: int, name: str, user_id: str, password: str, url: str = None):
        """
        Update an existing password record with new values.
        """
        cur = self.__db.cursor()
        cur.execute(
            "UPDATE passwords SET name = ?, user_id = ?, password = ?, url = ? WHERE id = ?",
            [name, user_id, password, url, id]
        )
        self.__db.commit()
        self.__save()

    def __save(self):
        
        if self.__key is None:
            return

        try:
            
            mem_db_bytes = io.BytesIO()
            conn_mem_for_dump = sqlite3.connect(':memory:')
            self.__db.backup(conn_mem_for_dump)
            
            
            
            
            
            
            
            temp_dump_db = sqlite3.connect(':memory:')
            self.__db.backup(temp_dump_db) 
            
            
            
            dump_sql = "".join(temp_dump_db.iterdump())
            temp_dump_db.close()
            db_content_bytes = dump_sql.encode('utf-8')

            
            cipher = AES.new(self.__key, AES.MODE_GCM)
            ciphertext, tag = cipher.encrypt_and_digest(db_content_bytes)
            nonce = cipher.nonce

            if os.path.exists("vault.db"):
                os.remove("vault.db")
                
            
            with open("vault.db", "wb") as f:
                f.write(nonce)  
                f.write(tag)    
                f.write(ciphertext)
                
        except sqlite3.Error as e:
            logging.error(f"Failed to prepare database for saving: {str(e)}")
            raise
        except OSError as e:
            logging.error(f"Failed to manage vault.db file: {str(e)}")
            raise
        except Exception as e: 
            logging.error(f"Encryption failed during save: {str(e)}")
            raise

    def __load(self):
        
        if self.__key is None:
            return False

        if not os.path.exists("vault.db"):
            return True

        try:
            
            with open("vault.db", "rb") as f:
                nonce = f.read(16)  
                tag = f.read(16)    
                ciphertext = f.read()

            
            cipher = AES.new(self.__key, AES.MODE_GCM, nonce=nonce)
            decrypted_db_content_bytes = cipher.decrypt_and_verify(ciphertext, tag)
            decrypted_sql_script = decrypted_db_content_bytes.decode('utf-8')

            
            tmp_db = sqlite3.connect(":memory:")
            tmp_db.executescript(decrypted_sql_script)
            
            try:
                self.__validate_schema(tmp_db)
                
                
                self.__db = sqlite3.connect(":memory:")
                self.__init_schema() 
                tmp_db.backup(self.__db)
                return True

            except (sqlite3.Error, ValueError) as e:
                logging.error(f"Invalid vault.db schema or decryption failed: {str(e)}")
                self.__db = sqlite3.connect(":memory:")
                self.__init_schema()
                self.__key = None
                return False

            finally:
                tmp_db.close()
                
        except (sqlite3.Error, OSError, ValueError) as e: 
            logging.error(f"Failed to load or decrypt vault.db: {str(e)}")
            # General failure, reset DB and key
            self.__db = sqlite3.connect(":memory:")
            self.__init_schema()
            self.__key = None # Key is now invalid
            return False # Indicate failure

    def verify_password(self, password):
        
        test_key = PBKDF2(password, "authentication_manager", 32, count=1000000, hmac_hash_module=SHA512)
        return test_key == self.__key

    def change_password(self, current_password, new_password):
        """
        Change the vault password.
        Returns True if successful, False if current password is incorrect.
        """
        if not self.verify_password(current_password):
            return False

        
        temp_db = sqlite3.connect(":memory:")
        self.__db.backup(temp_db)

        
        self.__key = PBKDF2(new_password, "authentication_manager", 32, count=1000000, hmac_hash_module=SHA512)
        keyring.set_password("authentication_manager", "key", self.__key.decode("charmap"))

        
        self.__db = temp_db
        self.__save()
        return True

    def set_temp_password(self, password):
        """Store password temporarily before security question setup."""
        self._temp_password = password

    def get_temp_password(self):
        return getattr(self, "_temp_password", None)

    def clear_temp_password(self):
        self._temp_password = None

    def lock_vault(self):
        """Clear the cached key from memory and system keyring to lock the vault."""
        self.__key = None
        try:
            keyring.delete_password("authentication_manager", "key")
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Security Questions
    # ------------------------------------------------------------------

    def _normalize_answer(self, answer):
        return answer.lower().strip()

    def _hash_answer(self, answer, salt):
        normalized = self._normalize_answer(answer)
        key = PBKDF2(normalized, salt, 32, count=100000, hmac_hash_module=SHA512)
        return base64.b64encode(key).decode("ascii")

    def save_security_questions(self, q1, a1, q2, a2):
        """Save security questions and hashed answers to vault.meta."""
        salt = os.urandom(16)
        meta = {
            "questions": [q1.strip(), q2.strip()],
            "answers": [
                self._hash_answer(a1, salt),
                self._hash_answer(a2, salt),
            ],
            "salt": base64.b64encode(salt).decode("ascii"),
        }
        with open(VAULT_META_FILE, "w") as f:
            json.dump(meta, f)

    def has_security_questions(self):
        return os.path.exists(VAULT_META_FILE)

    def get_security_questions(self):
        """Return the two security question strings (no answers)."""
        if not self.has_security_questions():
            return None, None
        with open(VAULT_META_FILE, "r") as f:
            meta = json.load(f)
        return meta["questions"][0], meta["questions"][1]

    def verify_security_answers(self, a1, a2):
        """Verify security question answers. Returns True if both match."""
        if not self.has_security_questions():
            return False
        with open(VAULT_META_FILE, "r") as f:
            meta = json.load(f)
        salt = base64.b64decode(meta["salt"])
        return (
            self._hash_answer(a1, salt) == meta["answers"][0]
            and self._hash_answer(a2, salt) == meta["answers"][1]
        )

    def reset_vault(self, new_password):
        """
        Delete the old encrypted vault and create a new empty one with
        a new password. Security questions are preserved.
        """
        if os.path.exists("vault.db"):
            os.remove("vault.db")
        try:
            keyring.delete_password("authentication_manager", "key")
        except Exception:
            pass
        self.__key = None
        self.__db = sqlite3.connect(":memory:")
        self.__init_schema()
        return self.derive_key(new_password)

    def delete_vault(self):
        """Permanently delete vault and metadata."""
        if os.path.exists("vault.db"):
            os.remove("vault.db")
        if os.path.exists(VAULT_META_FILE):
            os.remove(VAULT_META_FILE)
        try:
            keyring.delete_password("authentication_manager", "key")
        except Exception:
            pass
        self.__db = sqlite3.connect(":memory:")
        self.__init_schema()
        self.__key = None
