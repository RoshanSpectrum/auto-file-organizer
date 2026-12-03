import time

from organizer.engine import Organizer


class DirectoryWatcher:
    """Background polling daemon that triggers the Organizer at fixed intervals."""

    def __init__(self, organizer: Organizer, interval: int = 5) -> None:
        if interval < 1:
            raise ValueError("Polling interval must be at least 1 second.")
        self.organizer = organizer
        self.interval = interval
        self._running = False

    def start(self) -> None:
        """Start the polling loop and handle Ctrl+C gracefully."""
        self._running = True
        print(
            f"[WATCHER] Monitoring '{self.organizer.target_dir}' "
            f"every {self.interval}s... Press Ctrl+C to stop."
        )

        try:
            while self._running:
                try:
                    self.organizer.run()
                except Exception as exc:
                    # Log unexpected runtime errors without killing the background daemon
                    print(f"[WATCHER ERROR] Cycle failed: {exc}")

                time.sleep(self.interval)
        except KeyboardInterrupt:
            self.stop()

    def stop(self) -> None:
        """Signal the watcher loop to terminate cleanly."""
        self._running = False
        print("\n[WATCHER] Stopped cleanly.")