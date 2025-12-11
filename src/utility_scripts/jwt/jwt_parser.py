import base64
import json

def manual_jwt_split_and_decode(jwt_string):
    """
    Splits a JWT into its three parts and decodes the Header and Payload.

    Args:
        jwt_string (str): The JWT string.

    Returns:
        dict: A dictionary containing the header, payload, and signature.
    """
    try:
        # JWT parts: Header.Payload.Signature
        header_b64, payload_b64, signature = jwt_string.split('.')

        # Helper function to decode Base64URL
        def b64url_decode(data):
            # Base64URL replaces '-' with '+' and '_' with '/'
            # It also omits padding ('=') which must be added back
            padded_data = data + '=' * (-len(data) % 4)
            return base64.urlsafe_b64decode(padded_data).decode('utf-8')

        # Decode and parse the JSON parts
        header_json = b64url_decode(header_b64)
        payload_json = b64url_decode(payload_b64)

        header = json.loads(header_json)
        payload = json.loads(payload_json)

        return {
            "header": header,
            "payload": payload,
            "signature": signature
        }
    except ValueError:
        print("Error: Invalid JWT format (must have three parts separated by dots).")
        return None
    except Exception as e:
        print(f"An error occurred during decoding: {e}")
        return None

# Use the encoded JWT from the first example (replace with your actual token)
# IMPORTANT: This is for demonstration. Do not trust tokens decoded this way.
token_to_inspect = "{SOME_JWT_TOKEN_HERE}"

inspected_parts = manual_jwt_split_and_decode(token_to_inspect)

if inspected_parts:
    print("\n--- Manually Parsed Header (Unverified) ---")
    print(json.dumps(inspected_parts['header'], indent=4))
    print("\n--- Manually Parsed Payload (Unverified) ---")
    print(json.dumps(inspected_parts['payload'], indent=4))
    print("\n--- Signature ---")
    print(inspected_parts['signature'])