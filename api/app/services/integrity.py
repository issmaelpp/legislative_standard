import hashlib


def canonicalize(text: str) -> bytes:
    lines = text.replace("\r\n", "\n").split("\n")
    stripped = [line.rstrip() for line in lines]
    normalized = "\n".join(stripped)
    return normalized.encode("utf-8")


def sha256_hex(text: str) -> str:
    return hashlib.sha256(canonicalize(text)).hexdigest()
