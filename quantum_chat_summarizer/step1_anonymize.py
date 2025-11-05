import re
from typing import Dict, Tuple

def anonymize_chat_log(raw_chat_log: str) -> Tuple[str, Dict[str, str]]:
    """
    Anonymizes a chat log by replacing user identities with generic placeholders.

    Identifies usernames as any text before the first colon on a new line.
    
    Args:
        raw_chat_log: A string containing the multi-line chat log.

    Returns:
        A tuple containing:
        - (str): The anonymized chat log.
        - (dict): A mapping of {original_username: anonymized_id}
    """
    print("--- Anonymization Process Started (Raw Text) ---")
    
    # This regex captures the username (anything before the first colon)
    # It's simple and assumes 'username: message' format.
    # We also handle potential whitespace between username and colon.
    username_pattern = re.compile(r'^([^:]+?)\s*:')
    
    user_map: Dict[str, str] = {}
    anonymized_lines = []
    participant_counter = 1
    
    for line in raw_chat_log.strip().split('\n'):
        match = username_pattern.match(line)
        
        if match:
            original_username = match.group(1).strip()
            
            # If we haven't seen this user, assign them a new participant ID
            if original_username not in user_map:
                anonymized_id = f"Participant {participant_counter}"
                user_map[original_username] = anonymized_id
                participant_counter += 1
                print(f"Mapping new user '{original_username}' to '{anonymized_id}'")
            
            # Replace the original username with the anonymized ID
            anonymized_id = user_map[original_username]
            
            # Rebuild the line with the anonymized ID
            # This replaces only the first occurrence, preserving the message
            # We use match.group(0) which contains the full "Username:" part
            original_header = match.group(0)
            anonymized_line = line.replace(original_header, f"{anonymized_id}:", 1)
            anonymized_lines.append(anonymized_line)
        else:
            # If a line doesn't match (e.g., a system message or empty line),
            # append it as-is.
            anonymized_lines.append(line)
            
    anonymized_chat_log = "\n".join(anonymized_lines)
    print("--- Anonymization Process Finished ---")
    
    return anonymized_chat_log, user_map

# --- Main execution block to test the function ---
if __name__ == "__main__":
    
    # A sample chat log to test our function
    sample_log = """
system_alert: Chat started
User_Alice: Hey @Bob_123, did you see the project update?
Bob_123: Not yet! I was busy with the client call.
Bob_123: What was the main takeaway?
User_Alice: We need to refactor the auth module by Friday.
random_user_88: I can help with that!
User_Alice: Great, thanks @random_user_88!
Bob_123: Perfect.
"""

    print("--- Original Chat Log ---")
    print(sample_log)
    print("-" * 30)
    
    anonymized_log, user_mapping = anonymize_chat_log(sample_log)
    
    print("\n--- Anonymized Chat Log ---")
    print(anonymized_log)
    
    print("\n--- User Map (for reference) ---")
    import json
    print(json.dumps(user_mapping, indent=2))