"""
Minimal in-process event bus.

Khaata IQ's views used to only refresh their data when first opened, so
e.g. adding a product on the Products page wouldn't update the
Dashboard's "Products" count until you manually left and came back.

This module lets a controller announce that something changed
(`events.emit("data_changed")`) after a write, and lets any currently
open view subscribe to react (`events.subscribe("data_changed", fn)`).
Views MUST unsubscribe when destroyed (see unsubscribe / the
`subscribe_owned` helper) so a closed page's stale callback doesn't
keep firing.

This is intentionally simple - a dict of event name -> list of
callbacks - not a general framework. It only runs on the main/UI
thread; controllers call emit() from ordinary button-driven code, and
the RFID background thread never calls it directly (it goes through
`after()` first, same as every other UI touch from that thread).
"""

from collections import defaultdict

_subscribers = defaultdict(list)

# Common event names used across the app - not enforced, just documented.
DATA_CHANGED = "data_changed"          # any product/category/supplier/stock/sale write
PRODUCT_CHANGED = "product_changed"
STOCK_CHANGED = "stock_changed"
SALE_COMPLETED = "sale_completed"


def subscribe(event_name, callback):
    """Registers callback to run when event_name is emitted."""
    if callback not in _subscribers[event_name]:
        _subscribers[event_name].append(callback)


def unsubscribe(event_name, callback):
    """Removes a previously registered callback. Safe to call even
    if it was never subscribed (e.g. a view that never triggered a
    listener)."""
    if callback in _subscribers[event_name]:
        _subscribers[event_name].remove(callback)


def unsubscribe_all(callback):
    """Removes callback from every event - call this from a view's
    destroy() to guarantee no stale reference lingers, regardless of
    how many events it subscribed to."""
    for callbacks in _subscribers.values():
        if callback in callbacks:
            callbacks.remove(callback)


def emit(event_name, *args, **kwargs):
    """
    Calls every subscriber of event_name. A widget that was destroyed
    without unsubscribing could raise TclError - that's swallowed
    here (and printed) rather than letting one dead listener break
    every other subscriber's refresh.
    """
    for callback in list(_subscribers[event_name]):
        try:
            callback(*args, **kwargs)
        except Exception as error:
            print(f"[events] listener for '{event_name}' failed: {error}")
