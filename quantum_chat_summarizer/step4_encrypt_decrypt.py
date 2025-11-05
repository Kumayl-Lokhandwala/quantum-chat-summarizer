import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

# --- Constants ---
# AES-GCM standard nonce size is 12 bytes (96 bits)
NONCE_BYTES = 12
# Our key is 32 bytes (256 bits)
KEY_BYTES = 32

def encrypt_summary(summary_text: str, key: bytes) -> tuple[bytes, bytes]:
    """
    Encrypts a summary string using AES-256 GCM.

    Args:
        summary_text (str): The plaintext summary to encrypt.
        key (bytes): The 32-byte (256-bit) encryption key.
                     (This will be our quantum key).

    Returns:
        A tuple containing:
        - (bytes): The 12-byte nonce (must be saved for decryption).
        - (bytes): The encrypted ciphertext, which includes the auth tag.
    """
    print("--- Encryption Process Started ---")
    
    if len(key) != KEY_BYTES:
        raise ValueError(f"Key must be {KEY_BYTES} bytes, but got {len(key)}")

    # 1. Get the AESGCM cipher object
    aesgcm = AESGCM(key)
    
    # 2. Generate a cryptographically secure random 12-byte nonce
    # A new, unique nonce MUST be used for every encryption with the same key.
    nonce = os.urandom(NONCE_BYTES)
    
    # 3. Convert the summary string to bytes
    summary_bytes = summary_text.encode('utf-8')
    
    # 4. Encrypt the data.
    # AES-GCM is an "Authenticated Encryption with Associated Data" (AEAD)
    # cipher. It returns the ciphertext, which also contains the
    # authentication tag (a check to prevent tampering).
    print(f"Encrypting {len(summary_bytes)} bytes...")
    ciphertext = aesgcm.encrypt(
        nonce=nonce,
        data=summary_bytes,
        associated_data=None  # We are not using associated data here
    )
    
    print("--- Encryption Process Finished ---")
    
    # Return both the nonce and ciphertext, as both are needed to decrypt
    return nonce, ciphertext

def decrypt_summary(nonce: bytes, ciphertext: bytes, key: bytes) -> str:
    """
    Decrypts a summary string using AES-256 GCM.

    Args:
        nonce (bytes): The 12-byte nonce used during encryption.
        ciphertext (bytes): The encrypted data (output from encrypt_summary).
        key (bytes): The 32-byte (256-bit) encryption key.

    Returns:
        str: The original, decrypted summary string.
    """
    print("--- Decryption Process Started ---")
    
    if len(key) != KEY_BYTES:
        raise ValueError(f"Key must be {KEY_BYTES} bytes, but got {len(key)}")

    # 1. Get the AESGCM cipher object
    aesgcm = AESGCM(key)
    
    try:
        # 2. Decrypt the data.
        # This will automatically check the authentication tag.
        # If the key is wrong OR the ciphertext was tampered with,
        # it will raise an `InvalidTag` exception.
        decrypted_bytes = aesgcm.decrypt(
            nonce=nonce,
            data=ciphertext,
            associated_data=None
        )
        
        # 3. Convert the bytes back to a string
        summary_text = decrypted_bytes.decode('utf-8')
        
        print("--- Decryption Process Finished Successfully ---")
        return summary_text
        
    except InvalidTag:
        print("--- DECRYPTION FAILED: Invalid Key or Tampered Data ---")
        return "Error: Decryption failed. Data may be corrupt or key is wrong."
    except Exception as e:
        print(f"--- DECRYPTION FAILED: An unexpected error occurred ---")
        print(f"Details: {e}")
        return f"Error: {e}"

# --- Main execution block to test the functions ---
if __name__ == "__main__":
    
    # --- TEST 1: Successful Encryption & Decryption ---
    print("--- Test 1: Happy Path ---")
    
    # For this test, we use a CLASSICAL random key, since we aren't
    # running the qiskit script. Our app.py will use the quantum key.
    sample_key = os.urandom(KEY_BYTES)
    
    sample_summary = (
        "This is a secret summary.\n"
        "- Participant 1 must refactor the auth module.\n"
        "- Participant 2 will review the PR."
    )

    print(f"Original Summary:\n{sample_summary}\n")
    print(f"Using Key (hex): {sample_key.hex()}")

    # Encrypt
    nonce, encrypted_data = encrypt_summary(sample_summary, sample_key)
    
    print(f"\nNonce (hex): {nonce.hex()} ({len(nonce)} bytes)")
    print(f"Encrypted (hex): {encrypted_data.hex()} ({len(encrypted_data)} bytes)\n")
    
    # Decrypt
    decrypted_text = decrypt_summary(nonce, encrypted_data, sample_key)
    
    print(f"\nDecrypted Summary:\n{decrypted_text}\n")
    
    assert sample_summary == decrypted_text
    print("Test 1: SUCCESS!\n")
    
    # --- TEST 2: Failed Decryption (Bad Key) ---
    print("--- Test 2: Bad Key ---")
    
    # Generate a new, WRONG key
    bad_key = os.urandom(KEY_BYTES)
    print(f"Attempting decryption with bad key: {bad_key.hex()}")
    
    failed_text = decrypt_summary(nonce, encrypted_data, bad_key)
    
    print(f"\nResult: {failed_text}")
    assert failed_text.startswith("Error")
    print("Test 2: SUCCESS (Decryption failed as expected)")