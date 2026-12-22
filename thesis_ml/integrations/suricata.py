from .jsonl import import_jsonl


def import_eve_jsonl(path):
    return import_jsonl(path, "suricata_eve_export")
