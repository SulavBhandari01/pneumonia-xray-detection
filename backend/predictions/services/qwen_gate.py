import base64
import os
import requests
from typing import Tuple


QWEN_API_KEY = os.getenv("QWEN_API_KEY", "")
QWEN_API_ENDPOINT = os.getenv("QWEN_API_ENDPOINT", "") or os.getenv("QWEN_API_URL", "")


def is_xray_by_qwen(img_bytes: bytes) -> Tuple[bool, str]:
    """Call Qwen vision API to decide if this is a chest X-ray.

    Returns (is_xray, message). If the API key/endpoint are missing, we skip gating and allow.
    """
    if not QWEN_API_KEY or not QWEN_API_ENDPOINT:
        return True, "Qwen gate disabled (missing key or endpoint)"

    payload = {
        "model": os.getenv("QWEN_MODEL", "qwen-vl-plus"),
        "input": [
            {
                "image": base64.b64encode(img_bytes).decode("utf-8"),
                "text": "Is this a chest X-ray image? Answer only yes or no.",
            }
        ],
    }

    headers = {
        "Authorization": f"Bearer {QWEN_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        resp = requests.post(QWEN_API_ENDPOINT, json=payload, headers=headers, timeout=15)
        if not resp.ok:
            return False, f"Qwen API error: {resp.status_code}"
        data = resp.json()
        # Expect a text-like output; adjust as needed based on actual API schema
        out = "".join([str(data.get("output", ""))]).lower()
        is_xray = any(token in out for token in ["yes", "x-ray", "radiograph", "chest xray", "chest x-ray"])
        return is_xray, "Qwen gate" if is_xray else "Rejected by Qwen gate"
    except Exception as e:
        return False, f"Qwen gate request failed: {e}"

