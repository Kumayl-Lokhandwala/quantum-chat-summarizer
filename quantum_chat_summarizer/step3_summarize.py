import os
import google.generativeai as genai
from google.api_core import exceptions as google_exceptions

def summarize_chat(anonymized_chat_log: str, api_key: str) -> str:
    """
    Summarizes an anonymized chat log using the Google Gemini API.

    Args:
        anonymized_chat_log (str): The chat log text, already anonymized.
        api_key (str): The Google API Key for authentication.

    Returns:
        str: The AI-generated summary.
    """
    print("--- AI Summarization Process Started ---")
    
    if not api_key:
        print("Error: GOOGLE_API_KEY is not set.")
        return "Error: API Key not provided."
        
    try:
        # Configure the generative AI model
        genai.configure(api_key=api_key)
        
        # Define the system instruction for the model
        system_instruction = (
            "You are a helpful assistant specialized in summarizing chat logs. "
            "You will be given a chat log where users are anonymized as 'Participant 1', 'Participant 2', etc. "
            "Your task is to provide a concise, bullet-pointed summary of the conversation. "
            "Focus on key decisions, action items, and overall sentiment. "
            "Do NOT try to guess the real names of the participants. "
            "Always refer to them by their 'Participant' ID."
        )

        # Set up the model
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash-preview-09-2025",
            system_instruction=system_instruction
        )
        
        print("Sending anonymized chat to Gemini API...")
        
        # Create the prompt for the model
        prompt = (
            "Please summarize the following chat conversation:\n\n"
            f"{anonymized_chat_log}"
        )

        # Send the prompt to the model and get the response
        response = model.generate_content(prompt)
        
        summary = response.text.strip()
        print("--- AI Summarization Process Finished ---")
        return summary

    except (google_exceptions.PermissionDenied, google_exceptions.Unauthenticated) as e:
        print(f"\n--- ERROR: API Key is invalid or has insufficient permissions. ---")
        print(f"Details: {e}")
        return "Error: Invalid API Key. Please check your key and permissions."
    except Exception as e:
        # Handle other potential errors (e.g., network issues, content blocking)
        print(f"\n--- ERROR: An error occurred during summarization. ---")
        print(f"Details: {e}")
        return f"Error: {e}"

# --- Main execution block to test the function ---
if __name__ == "__main__":
    
    # Use python-dotenv to load .env file (if it exists)
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("Loaded .env file.")
    except ImportError:
        print("dotenv not installed, skipping. Reading from environment.")

    # Get the API key from environment variables
    API_KEY = os.getenv("GOOGLE_API_KEY")
    
    if not API_KEY:
        print("--- WARNING ---")
        print("GOOGLE_API_KEY environment variable not found.")
        print("Please create a .env file with GOOGLE_API_KEY='YOUR_KEY_HERE'")
        print("Skipping test summarization.")
    else:
        # A sample anonymized log to test our function
        sample_anonymized_log = """
Participant 1: Hey Participant 2, did you see the project update?
Participant 2: Not yet! I was busy with the client call.
Participant 2: What was the main takeaway?
Participant 1: We need to refactor the auth module by Friday.
Participant 3: I can help with that!
Participant 1: Great, thanks Participant 3!
Participant 2: Perfect.
"""

        print("\n--- Sending Sample Log to Summarizer ---")
        print(sample_anonymized_log)
        print("-" * 30)
        
        summary_text = summarize_chat(sample_anonymized_log, API_KEY)
        
        print("\n--- Generated Summary ---")
        print(summary_text)