# Implementation notes
- A Gemini key is kept for the session in session_api_key; it is saved (Fernet) only if "Remember my key" is ticked.
- Later features must use the session key first, then decrypt the saved one for that user_id.
- Account deletion must also remove uploaded files once uploads exist.
