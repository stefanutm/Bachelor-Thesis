from .jsonl import import_jsonl


def import_firewall_export(path):
    return import_jsonl(path, "opnsense_export")
