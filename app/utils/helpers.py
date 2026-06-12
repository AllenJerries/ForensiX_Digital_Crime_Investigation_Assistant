import os
import re


def save_uploaded_file(uploaded_file, upload_dir):
    os.makedirs(upload_dir, exist_ok=True)
    safe_name = re.sub(r"[^A-Za-z0-9_.-]", "_", uploaded_file.name)
    path = os.path.join(upload_dir, safe_name)

    with open(path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return path


def safe_join_text(parts):
    return "\n".join([p for p in parts if p and str(p).strip()])
