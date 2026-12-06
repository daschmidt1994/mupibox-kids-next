"""SIGTERM while the main loop is inside client.publish() must end mqtt.py at once.

06.12.2026, mupibox-jakob: stopping mupi_mqtt took 69.5 s (14 boots before: about 1 s each), and with it the whole
power-off - the box looked like it did not switch off (ended by the broker's keep-alive timeout, result code 16).
Suspected: the signal handler called client.loop_stop() and publish() while the interrupted main thread was inside
publish(). A smoke test with real paho 2.1 did not reproduce the hang, so this test covers the handler's contract:
it must not call into the client, and the goodbye happens after the main loop was left.

The stand-in client below: publish() holds a lock that the network thread needs, and loop_stop() joins the network
thread (with a time limit, so that a deadlock fails the test instead of hanging).

Run: python3 scripts/mqtt/test_mqtt_shutdown.py
"""

import importlib.util
import os
import signal
import sys
import threading
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))

# mqtt.py imports hardware and network modules that are not needed here
for name in ("alsaaudio", "netifaces", "requests", "paho", "paho.mqtt", "paho.mqtt.client"):
    sys.modules.setdefault(name, types.ModuleType(name))
sys.modules["paho.mqtt"].client = sys.modules["paho.mqtt.client"]
sys.modules["paho"].mqtt = sys.modules["paho.mqtt"]

spec = importlib.util.spec_from_file_location("mupi_mqtt", os.path.join(HERE, "mqtt.py"))
mupi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mupi)


class FakeClient:
    def __init__(self):
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.deadlock = False
        self.published = []
        self.thread = threading.Thread(target=self._network, daemon=True)
        self.thread.start()

    def _network(self):
        while not self.stop.is_set():
            with self.lock:
                pass
            time.sleep(0.01)

    def publish(self, topic, payload=None, **kwargs):
        # (paho's lock is not re-entrant either: a publish from the signal handler waits for the interrupted one)
        if not self.lock.acquire(timeout=3):
            self.deadlock = True
            return
        try:
            self.published.append((topic, payload))
            if payload == "signal-here":
                os.kill(os.getpid(), signal.SIGTERM)
                time.sleep(0.2)  # the handler runs during this, the lock still held
        finally:
            self.lock.release()

    def disconnect(self):
        pass

    def loop_stop(self):
        self.stop.set()
        self.thread.join(timeout=3)
        if self.thread.is_alive():
            self.deadlock = True


failed = 0


def check(name, ok):
    global failed
    print(("  ✔ " if ok else "  ✘ ") + name)
    if not ok:
        failed += 1


mupi.mqtt_topic = "mupibox/test"
mupi.mqtt_clientId = "test"
fake = FakeClient()
mupi.client = fake
signal.signal(signal.SIGTERM, mupi.handle_shutdown)

start = time.monotonic()
exited = False
try:
    fake.publish("mupibox/test/volume", "signal-here")
except SystemExit:
    exited = True
# what main() does on the way out (its finally block)
if exited and hasattr(mupi, "stop_client"):
    mupi.stop_client()
elapsed = time.monotonic() - start

check("SIGTERM während publish(): Dienst endet", exited)
check("kein Deadlock zwischen loop_stop() und publish()", not fake.deadlock)
check(f"endet in unter 2 s (waren {elapsed:.1f} s)", elapsed < 2)
check("meldet sich beim Broker ab (offline)", ("mupibox/test/test/state", "offline") in fake.published)

print("fehlgeschlagen: %d" % failed)
sys.exit(1 if failed else 0)