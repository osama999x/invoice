"""Invoice allowance: the license server when license.json has a URL, otherwise the local cap."""

from i18n import tr
import demo_limit
import license_client


def using_server():
    return license_client.using_server()


def limit_total():
    if using_server():
        value = license_client.limit_total()
        return demo_limit.LIMIT if value is None else value
    return demo_limit.LIMIT


def remaining():
    if using_server():
        try:
            license_client.refresh()
        except Exception:
            return 0
        value = license_client.remaining()
        return 0 if value is None else value
    return demo_limit.remaining()


def can_process():
    if using_server():
        try:
            decision = license_client.refresh()
        except Exception:
            return False
        return bool(decision and decision.get("allowed"))
    return demo_limit.can_process()


def consume():
    if using_server():
        try:
            return license_client.take_slot()
        except Exception:
            return False
    return demo_limit.consume()


def block_reason():
    if not using_server():
        return tr("demo.reason", limit=demo_limit.LIMIT)
    reason = license_client.block_reason()
    if reason == "stopped":
        return tr("license.stopped")
    if reason == "pending":
        return tr("license.pending")
    if reason == "limit":
        return tr("license.limit", used=limit_total() - remaining(), limit=limit_total())
    if reason == "":
        return tr("license.offline")
    return tr("license.offline")
