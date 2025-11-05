import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv

# --- Import our project modules ---
from quantum_chat_summarizer.step1_anonymize import anonymize_chat_log
from quantum_chat_summarizer.step2_qrng import generate_quantum_key
from quantum_chat_summarizer.step3_summarize import summarize_chat
from quantum_chat_summarizer.step4_encrypt_decrypt import encrypt_summary, decrypt_summary # Import decrypt

# --- App Initialization ---
app = Flask(__name__)
load_dotenv()

# Load the Google API Key when the server starts
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    print("=" * 50)
    print(" FATAL ERROR: GOOGLE_API_KEY not found in .env file! ")
    print(" The API server cannot start without it.")
    print("=" * 50)

@app.route("/summarize", methods=["POST"])
def handle_summarize_request():
    """
    This is the main API endpoint.
    It expects a JSON payload: {"chat_log": "..."}
    
    It returns a JSON payload with encrypted data AND (for testing)
    the decrypted summary.
    """
    print("\n--- Received new /summarize request ---")
    
    if not API_KEY:
        return jsonify({"error": "Server is not configured. Missing API_KEY."}), 500

    data = request.get_json()
    if not data or "chat_log" not in data:
        print("Error: Request body missing 'chat_log'")
        return jsonify({"error": "Invalid request. 'chat_log' key missing in JSON body."}), 400
        
    raw_chat_log = data["chat_log"]
    print(f"Received chat log (first 50 chars): '{raw_chat_log[:50]}...'")

    try:
        # ========================================
        # STEP 1: ANONYMIZE
        # ========================================
        anonymized_log, _ = anonymize_chat_log(raw_chat_log)
        print("Step 1: Anonymization complete.")

        # ========================================
        # STEP 2: GENERATE QUANTUM KEY
        # ========================================
        quantum_key = generate_quantum_key(bits=256)
        print(f"Step 2: Quantum key generated ({len(quantum_key)} bytes).")

        # ========================================
        # STEP 3: SUMMARIZE
        # ========================================
        summary_text = summarize_chat(anonymized_log, API_KEY)
        if summary_text.startswith("Error:"):
            print(f"Error in Step 3: {summary_text}")
            return jsonify({"error": f"Summarization failed: {summary_text}"}), 500
        print(f"Step 3: AI summary complete: '{summary_text[:50]}...'")

        # ========================================
        # STEP 4: ENCRYPT
        # ========================================
        nonce, encrypted_summary = encrypt_summary(summary_text, quantum_key)
        print("Step 4: Encryption complete.")

        # ========================================
        # STEP 5: VERIFY (FOR TESTING ONLY)
        # ========================================
        # In a real-world app, you would NOT do this here.
        # The key and encrypted data would be stored separately.
        try:
            decrypted_summary = decrypt_summary(nonce, encrypted_summary, quantum_key)
            print("Step 5 (Verification): Decryption successful.")
        except Exception as e:
            print(f"Step 5 (Verification): Decryption FAILED: {e}")
            decrypted_summary = f"DECRYPTION_FAILED: {e}"
        
        # ========================================
        # RESPOND
        # ========================================
        # We now add the decrypted summary to our response
        response_data = {
            "quantum_key_hex": quantum_key.hex(),
            "nonce_hex": nonce.hex(),
            "encrypted_summary_hex": encrypted_summary.hex(),
            "decrypted_summary_for_testing": decrypted_summary  # <-- HERE IS THE NEW FIELD
        }
        
        print("--- Successfully processed request. Sending all data (incl. test decryption). ---")
        return jsonify(response_data), 200

    except Exception as e:
        print(f"--- UNEXPECTED SERVER ERROR ---")
        print(f"Error: {e}")
        return jsonify({"error": f"An unexpected server error occurred: {str(e)}"}), 500

# --- This makes the server runnable from the command line ---
if __name__ == "__main__":
    print("--- Starting Quantum Privacy API Server (Test Mode) ---")
    print("Available at: http://127.0.0.1:5000")
    print("Endpoint: POST /summarize")
    app.run(debug=True, port=5000)