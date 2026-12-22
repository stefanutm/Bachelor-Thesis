from .jsonl import import_jsonl


def import_alerts(path):
    return import_jsonl(path, "wazuh_export")
