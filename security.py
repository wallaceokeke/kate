import os

def secure_user_file(path):
    # On Windows, set file as hidden (basic protection)
    if os.name == "nt":
        os.system(f'attrib +h "{path}"')
    # For more security, consider encryption (not shown here)