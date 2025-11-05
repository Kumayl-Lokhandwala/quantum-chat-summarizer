import os
from dotenv import load_dotenv

# --- Import our project modules ---
# Each 'step' module exposes a primary function.
from quantum_chat_summarizer.step1_anonymize import anonymize_chat_log
from quantum_chat_summarizer.step2_qrng import generate_quantum_key
from quantum_chat_summarizer.step3_summarize import summarize_chat
from quantum_chat_summarizer.step4_encrypt_decrypt import encrypt_summary, decrypt_summary

def run_agent_pipeline():
    """
    Executes the full quantum privacy-preserving summarizer pipeline.
    """
    
    # --- Load Environment Variables ---
    # This securely loads your GOOGLE_API_KEY from the .env file
    load_dotenv()
    API_KEY = os.getenv("GOOGLE_API_KEY")
    
    if not API_KEY:
        print("=" * 50)
        print(" ERROR: GOOGLE_API_KEY not found! ")
        print(" Please create a '.env' file in this directory and add:")
        print(" GOOGLE_API_KEY='YOUR_API_KEY_HERE'")
        print("=" * 50)
        return
        
    print("--- Quantum Privacy Agent: STARTING ---")
    
    # --- Sample Input Chat Log ---
    sample_raw_log = """
User_Alice: Hey @Bob_123, did you see the project update?
Bob_123: Not yet! I was busy with the client call.
Bob_123: What was the main takeaway?
User_Alice: We need to refactor the auth module by Friday.
random_user_88: I can help with that!
User_Alice: Great, thanks @random_user_88!
Bob_123: Perfect.
    """
    print("\n--- [INPUT] Original Chat Log ---")
    print(sample_raw_log)

    # ========================================
    # STEP 1: ANONYMIZE
    # ========================================
    anonymized_log, user_map = anonymize_chat_log(sample_raw_log)
    print("\n--- [STEP 1] Anonymized Chat Log ---")
    print(anonymized_log)
    print("\n--- [STEP 1] User Map ---")
    print(user_map)

    # ========================================
    # STEP 2: GENERATE QUANTUM KEY
    # ========================================
    # This is the core quantum part. We generate a 256-bit (32-byte) key.
    quantum_key = generate_quantum_key(bits=256)
    print("\n--- [STEP 2] Generated Quantum Key ---")
    print(f"Key Length: {len(quantum_key)} bytes (256 bits)")
    print(f"Key (hex):  {quantum_key.hex()}")

    # ========================================
    # STEP 3: SUMMARIZE
    # ========================================
    # We send the *anonymized* log to the AI.
    summary_text = summarize_chat(anonymized_log, API_KEY)
    print("\n--- [STEP 3] AI-Generated Summary ---")
    print(summary_text)
    
    if summary_text.startswith("Error:"):
        print("\n--- PIPELINE HALTED due to summarization error. ---")
        return

    # ========================================
    # STEP 4: ENCRYPT
    # ========================================
    # We use the quantum key to encrypt the AI summary.
    nonce, encrypted_summary = encrypt_summary(summary_text, quantum_key)
    print("\n--- [STEP 4] Encrypted Summary ---")
    print(f"Nonce (hex):      {nonce.hex()}")
    print(f"Ciphertext (hex): {encrypted_summary.hex()}")

    # ========================================
    # (Verification): DECRYPT
    # ========================================
    # As a final check, we use our key and nonce to decrypt the data
    # and prove the pipeline works end-to-end.
    print("\n--- [VERIFICATION] Attempting Decryption... ---")
    decrypted_text = decrypt_summary(nonce, encrypted_summary, quantum_key)
    
    print("\n--- [VERIFICATION] Decrypted Summary ---")
    print(decrypted_text)
    
    # --- Final Check ---
    if decrypted_text == summary_text:
        print("\n--- SUCCESS: Decryption matches original summary! ---")
    else:
        print("\n--- FAILURE: Decryption does not match. Check logic. ---")

    print("\n--- Quantum Privacy Agent: FINISHED ---")

# --- This makes the script runnable from the command line ---
if __name__ == "__main__":
    run_agent_pipeline()