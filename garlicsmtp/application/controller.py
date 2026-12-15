# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import threading
from pathlib import Path
from garlicsmtp.application.context import (
    ApplicationContext,
)
from garlicsmtp.application.status import (
    ApplicationStatus,
)
from garlicsmtp.application.status_provider import (
    ApplicationStatusProvider,
)
from garlicsmtp.application.event import (
    ApplicationEventSource,
)


class ApplicationController:

    def __init__(
        self,
        context: ApplicationContext,
    ) -> None:
        self.context = context

        self._onion_website_configuration: tuple[
            bool, str | None
        ] = (False, None)

        self.status_provider = (
            ApplicationStatusProvider(
                context
            )
        )

        self._runtime_thread: (
            threading.Thread | None
        ) = None

        self._runtime_thread_lock = (
            threading.RLock()
        )

    def configure_onion_website(
        self,
        *,
        enabled: bool,
        index_path: str | None,
    ) -> None:
        if type(enabled) is not bool:
            raise TypeError(
                "Website enabled must be a boolean"
            )

        if index_path is not None and not isinstance(
            index_path, str
        ):
            raise TypeError(
                "Website index path must be a string or None"
            )

        http_service = (
            self.context.onion_presence_http_service
        )

        if enabled:
            if http_service is None:
                raise RuntimeError(
                    "Onion HTTP service is not configured"
                )

            if (
                not index_path
                or not Path(index_path).is_file()
            ):
                raise ValueError(
                    "Website index must be an existing file"
                )

            index_file = Path(index_path).absolute()

            website_root = index_file.parent.resolve()

            application_root = (
                self.context.paths.root_dir.resolve()
            )

            if (
                website_root.is_relative_to(application_root)
                or application_root.is_relative_to(website_root)
            ):
                raise ValueError(
                    "Website directory must not overlap "
                    "GarlicSMTP application data"
                )

            index_path = str(
                website_root / index_file.name
            )

        self._onion_website_configuration = (
            enabled,
            index_path,
        )

    def _apply_onion_website_configuration(
        self,
    ) -> None:
        http_service = (
            self.context.onion_presence_http_service
        )

        if http_service is None:
            return

        enabled, index_path = (
            self._onion_website_configuration
        )

        try:
            http_service.configure_website(
                enabled=enabled,
                index_path=index_path,
            )

        except Exception:
            self._onion_website_configuration = (
                False,
                None,
            )

            http_service.configure_website(
                enabled=False,
                index_path=None,
            )

            raise

    def start(
        self,
    ) -> ApplicationStatus:
        http_service = (
            self.context.onion_presence_http_service
        )

        if (
            http_service is not None
            and not http_service.running
        ):
            self._apply_onion_website_configuration()

        self.context.runtime.start()
        self._start_runtime_loop()

        self.context.event_service.info(
            ApplicationEventSource.APPLICATION,
            "Application started",
        )

        return self.status()


    def stop(
        self,
    ) -> ApplicationStatus:
        self.context.runtime.stop()
        self._stop_runtime_loop()

        self.context.event_service.info(
            ApplicationEventSource.APPLICATION,
            "Application stopped",
        )

        return self.status()


    def restart(
        self,
    ) -> ApplicationStatus:
        self.context.runtime.stop()
        self._stop_runtime_loop()

        self._apply_onion_website_configuration()

        self.context.runtime.start()
        self._start_runtime_loop()

        self.context.event_service.info(
            ApplicationEventSource.APPLICATION,
            "Application restarted",
        )

        return self.status()


    def status(
        self,
    ) -> ApplicationStatus:
        return self.status_provider.snapshot()

    def subscribe(
        self,
        listener,
    ) -> None:
        self.context.event_hub.subscribe(
            listener
        )

    def retry_pending(
        self,
    ) -> int:
        return self.context.queue.retry_pending()


    def unsubscribe(
        self,
        listener,
    ) -> None:
        self.context.event_hub.unsubscribe(
            listener
        )

    def _start_runtime_loop(
        self,
    ) -> None:
        with self._runtime_thread_lock:
            if (
                self._runtime_thread is not None
                and self._runtime_thread.is_alive()
            ):
                return

            self._runtime_thread = threading.Thread(
                target=self.context.runtime.run,
                daemon=True,
                name="garlicsmtp-runtime",
            )

            self._runtime_thread.start()


    def _stop_runtime_loop(
        self,
    ) -> None:
        with self._runtime_thread_lock:
            thread = self._runtime_thread

        if thread is None:
            return

        thread.join(
            timeout=3
        )

        with self._runtime_thread_lock:
            if self._runtime_thread is thread:
                self._runtime_thread = None
