# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from pathlib import Path
import http.client
import pytest

from garlicsmtp.application.onion_presence_http_service import (
    OnionPresenceHttpService,
)
from garlicsmtp.application.controller import (
    ApplicationController,
)
from garlicsmtp.application.context import (
    ApplicationContext,
)
from garlicsmtp.configuration import (
    ApplicationPaths,
    ApplicationSettings,
)
from garlicsmtp.core.engine.runtime import Runtime
from garlicsmtp.core.pipeline import Pipeline
from garlicsmtp.logger import Logger
from garlicsmtp.queue.manager import QueueManager
from garlicsmtp.queue.worker import QueueWorker
from garlicsmtp.storage.store import MessageStore
from garlicsmtp.transport.dummy import (
    DummyTransport,
)
from garlicsmtp.transport.manager import (
    TransportManager,
)
from garlicsmtp.application.event_hub import (
    ApplicationEventHub,
)
from garlicsmtp.application.tor_status import (
    TorStatus,
)
from garlicsmtp.application.event_log import (
    ApplicationEventLog,
)
from garlicsmtp.application.event_service import (
    ApplicationEventService,
)
from garlicsmtp.security.encryption_key_store import (
    MemoryEncryptionKeyStore,
)


class FakeServer:

    def __init__(self):
        self.running = False
        self.active_connections = 0
        self.pipeline = Pipeline()
        self.store = None

    def start(self):
        self.running = True

    def stop(self):
        self.running = False

    def tick(self):
        pass

class FakeOnionService:

    def __init__(self):
        self.hostname = None

    def start(self):
        pass

    def stop(self):
        pass

class FakeTorMonitor:

    def __init__(self):
        self.running = False

        self.status = TorStatus(
            enabled=True,
            socks_host="127.0.0.1",
            socks_port=9050,
            socks_available=False,
            control_enabled=False,
            control_host="127.0.0.1",
            control_port=9051,
            control_available=False,
            authenticated=False,
            authentication_method=(
                "DISABLED"
            ),
            version=None,
            bootstrap_progress=None,
            bootstrap_summary=None,
            built_circuits=0,
            active_streams=0,
            new_circuits_allowed=False,
            new_circuits_available=False,
            last_error=(
                "Tor control is disabled"
            ),
            socks_listeners=(),
            control_listeners=(),
            onion_smtp_port=25,
        )

    def start(self):
        self.running = True

    def stop(self):
        self.running = False

    def tick(self):
        pass

def build_context() -> ApplicationContext:
    paths = ApplicationPaths(
        root_dir=Path(
            "/tmp/garlicsmtp-controller"
        )
    )

    settings = ApplicationSettings()
    logger = Logger()
    event_hub = ApplicationEventHub()
    event_log = ApplicationEventLog()

    event_service = ApplicationEventService(
        event_log=event_log,
        event_hub=event_hub,
    )
    store = MessageStore()
    queue = QueueManager()

    transport = TransportManager(
        default_transport=DummyTransport(),
    )

    pipeline = Pipeline()

    smtp_server = FakeServer()
    smtp_server.pipeline = pipeline

    imap_server = FakeServer()
    imap_server.store = store

    queue_worker = QueueWorker(
        queue=queue,
        transport=transport,
        logger=logger,
    )
    tor_monitor = FakeTorMonitor()
    onion_service = FakeOnionService()

    runtime = Runtime(
        services=[
            smtp_server,
            onion_service,
            imap_server,
            queue_worker,
            tor_monitor,
        ],
        tasks=[
            smtp_server,
            imap_server,
            queue_worker,
            tor_monitor,
        ],
        logger=logger,
    )

    encryption_key_store = MemoryEncryptionKeyStore()

    return ApplicationContext(
        paths=paths,
        settings=settings,
        logger=logger,
        event_hub=event_hub,
        event_log=event_log,
        event_service=event_service,
        store=store,
        queue=queue,
        transport=transport,
        pipeline=pipeline,
        signer=None,
        encryption_key_store=encryption_key_store,
        smtp_server=smtp_server,
        imap_server=imap_server,
        queue_worker=queue_worker,
        onion_service=onion_service,
        tor_monitor=tor_monitor,
        runtime=runtime,
    )


def test_application_controller_starts_application():
    context = build_context()

    controller = ApplicationController(
        context
    )

    status = controller.start()

    assert status.running is True
    assert status.smtp_running is True
    assert status.imap_running is True
    assert status.queue_worker_running is True

def test_application_controller_stops_application():
    context = build_context()

    controller = ApplicationController(
        context
    )

    controller.start()

    status = controller.stop()

    assert status.running is False
    assert status.smtp_running is False
    assert status.imap_running is False
    assert status.queue_worker_running is False

def test_application_controller_restarts_application():
    context = build_context()

    controller = ApplicationController(
        context
    )

    controller.start()

    status = controller.restart()

    assert status.running is True
    assert status.smtp_running is True
    assert status.imap_running is True
    assert status.queue_worker_running is True

def test_application_controller_returns_status():
    context = build_context()

    controller = ApplicationController(
        context
    )

    status = controller.status()

    assert status.running is False
    assert status.hostname == (
        "garlicsmtp.local"
    )


def test_application_controller_retries_pending_messages():
    context = build_context()

    calls = []

    def retry_pending():
        calls.append("retry_pending")
        return 3

    context.queue.retry_pending = retry_pending

    controller = ApplicationController(
        context
    )

    retried = controller.retry_pending()

    assert retried == 3
    assert calls == [
        "retry_pending",
    ]


def test_application_controller_records_start_event():
    context = build_context()

    controller = ApplicationController(
        context
    )

    controller.start()

    events = context.event_log.snapshot()

    assert len(events) == 1
    assert events[0].message == (
        "Application started"
    )


def test_application_controller_records_stop_event():
    context = build_context()

    controller = ApplicationController(
        context
    )

    controller.start()
    controller.stop()

    assert [
        event.message
        for event in (
            context.event_log.snapshot()
        )
    ] == [
        "Application started",
        "Application stopped",
    ]


def test_application_controller_records_restart_event():
    context = build_context()

    controller = ApplicationController(
        context
    )

    controller.restart()

    assert [
        event.message
        for event in (
            context.event_log.snapshot()
        )
    ] == [
        "Application restarted",
    ]

def test_application_controller_runs_runtime_loop():
    context = build_context()

    controller = ApplicationController(
        context
    )

    controller.start()

    assert (
        controller._runtime_thread
        is not None
    )

    assert (
        controller._runtime_thread
        .is_alive()
    )

    controller.stop()

    assert controller._runtime_thread is None


def build_context_with_http(
    *,
    website_enabled=False,
    website_index_path=None,
):
    context = build_context()

    http_service = OnionPresenceHttpService(
        port=0,
        website_enabled=website_enabled,
        website_index_path=website_index_path,
    )

    context.onion_presence_http_service = http_service

    context.runtime.services.insert(
        1,
        http_service,
    )

    return context, http_service


def request_controller_http(service, path):
    connection = http.client.HTTPConnection(
        "127.0.0.1",
        service.port,
        timeout=2,
    )

    try:
        connection.request("GET", path)
        response = connection.getresponse()

        return response.status, response.read()

    finally:
        connection.close()


def test_application_controller_applies_authorized_website_on_start(
    tmp_path,
):
    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Authorized website</body></html>"
    website_index.write_bytes(website_content)

    context, http_service = build_context_with_http()

    controller = ApplicationController(context)

    try:
        controller.configure_onion_website(
            enabled=True,
            index_path=str(website_index),
        )

        controller.start()

        assert http_service.running is True
        assert http_service.website_enabled is True

        assert request_controller_http(
            http_service,
            "/",
        ) == (
            200,
            website_content,
        )

    finally:
        controller.stop()


@pytest.mark.parametrize(
    "initially_enabled",
    [False, True],
)
def test_application_controller_applies_website_changes_on_restart(
    tmp_path,
    initially_enabled,
):
    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Authorized website</body></html>"
    website_index.write_bytes(website_content)

    static_file = tmp_path / "public.txt"
    static_content = b"Authorized public content"
    static_file.write_bytes(static_content)

    context, http_service = build_context_with_http()

    controller = ApplicationController(context)

    def assert_website_mode(enabled):
        status, body = request_controller_http(
            http_service,
            "/",
        )

        assert status == 200

        if enabled:
            assert body == website_content

            assert request_controller_http(
                http_service,
                "/public.txt",
            ) == (
                200,
                static_content,
            )
        else:
            assert website_content not in body

            status, body = request_controller_http(
                http_service,
                "/public.txt",
            )

            assert status == 404
            assert static_content not in body

        assert request_controller_http(
            http_service,
            "/health",
        ) == (
            200,
            b"OK",
        )

    try:
        if initially_enabled:
            controller.configure_onion_website(
                enabled=True,
                index_path=str(website_index),
            )

        controller.start()

        assert_website_mode(initially_enabled)

        controller.configure_onion_website(
            enabled=not initially_enabled,
            index_path=str(website_index),
        )

        assert http_service.running is True
        assert http_service.website_enabled is initially_enabled

        assert_website_mode(initially_enabled)

        controller.restart()

        assert http_service.running is True
        assert http_service.website_enabled is (
            not initially_enabled
        )

        assert_website_mode(not initially_enabled)

        assert context.onion_presence_http_service is http_service

    finally:
        controller.stop()

    assert website_index.read_bytes() == website_content
    assert static_file.read_bytes() == static_content


def test_application_controller_does_not_inherit_website_authorization(
    tmp_path,
):
    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Unauthorized website</body></html>"
    website_index.write_bytes(website_content)

    static_file = tmp_path / "private.txt"
    static_content = b"Not authorized for publication"
    static_file.write_bytes(static_content)

    context, http_service = build_context_with_http(
        website_enabled=True,
        website_index_path=str(website_index),
    )

    context.settings.tor.onion_website_enabled = True
    context.settings.tor.onion_website_index_path = str(
        website_index
    )

    controller = ApplicationController(context)

    try:
        controller.start()

        assert http_service.website_enabled is False

        status, body = request_controller_http(
            http_service,
            "/",
        )

        assert status == 200
        assert website_content not in body

        status, body = request_controller_http(
            http_service,
            "/private.txt",
        )

        assert status == 404
        assert static_content not in body

        assert request_controller_http(
            http_service,
            "/health",
        ) == (
            200,
            b"OK",
        )

    finally:
        controller.stop()


def test_application_controller_rejects_website_without_http_service(
    tmp_path,
):
    website_index = tmp_path / "index.html"
    website_index.write_text(
        "<html><body>Website</body></html>",
        encoding="utf-8",
    )

    context = build_context()

    context.settings.tor.enabled = False

    assert context.onion_presence_http_service is None

    controller = ApplicationController(context)

    with pytest.raises(RuntimeError):
        controller.configure_onion_website(
            enabled=True,
            index_path=str(website_index),
        )

    assert context.onion_presence_http_service is None
    assert controller.status().running is False


@pytest.mark.parametrize(
    "enabled,path_kind,error_type",
    [
        (True, "none", ValueError),
        (True, "empty", ValueError),
        (True, "missing", ValueError),
        (True, "directory", ValueError),
        (1, "valid", TypeError),
        ("true", "valid", TypeError),
        (False, "integer", TypeError),
    ],
)
def test_application_controller_rejects_invalid_website_configuration(
    tmp_path,
    enabled,
    path_kind,
    error_type,
):
    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Authorized website</body></html>"
    website_index.write_bytes(website_content)

    paths = {
        "none": None,
        "empty": "",
        "missing": str(tmp_path / "missing.html"),
        "directory": str(tmp_path),
        "valid": str(website_index),
        "integer": 123,
    }

    context, http_service = build_context_with_http()
    controller = ApplicationController(context)

    try:
        controller.configure_onion_website(
            enabled=True,
            index_path=str(website_index),
        )

        with pytest.raises(error_type):
            controller.configure_onion_website(
                enabled=enabled,
                index_path=paths[path_kind],
            )

        assert http_service.running is False
        assert http_service.website_enabled is False

        controller.start()

        assert http_service.website_enabled is True
        assert http_service.website_index_path == str(
            website_index
        )

        assert request_controller_http(
            http_service,
            "/",
        ) == (
            200,
            website_content,
        )

    finally:
        controller.stop()


def test_application_controller_preserves_website_authorization_after_stop(
    tmp_path,
):
    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Session website</body></html>"
    website_index.write_bytes(website_content)

    context, http_service = build_context_with_http()
    controller = ApplicationController(context)

    try:
        controller.configure_onion_website(
            enabled=True,
            index_path=str(website_index),
        )

        controller.start()

        assert request_controller_http(
            http_service,
            "/",
        ) == (200, website_content)

        controller.stop()

        assert http_service.running is False

        controller.start()

        assert http_service.website_enabled is True

        assert request_controller_http(
            http_service,
            "/",
        ) == (200, website_content)

        controller.stop()

        new_controller = ApplicationController(context)

        try:
            new_controller.start()

            assert http_service.website_enabled is False

            status, body = request_controller_http(
                http_service,
                "/",
            )

            assert status == 200
            assert website_content not in body

        finally:
            new_controller.stop()

    finally:
        controller.stop()


@pytest.mark.parametrize(
    "already_running",
    [False, True],
)
def test_application_controller_revokes_website_authorization_on_apply_failure(
    tmp_path,
    already_running,
):
    website_index = tmp_path / "index.html"
    website_content = b"<html><body>Authorized website</body></html>"
    website_index.write_bytes(website_content)

    static_file = tmp_path / "public.txt"
    static_content = b"Website static content"
    static_file.write_bytes(static_content)

    context, http_service = build_context_with_http()
    controller = ApplicationController(context)

    try:
        controller.configure_onion_website(
            enabled=True,
            index_path=str(website_index),
        )

        if already_running:
            controller.start()

            assert request_controller_http(
                http_service,
                "/",
            ) == (200, website_content)

        website_index.unlink()

        with pytest.raises(ValueError):
            if already_running:
                controller.restart()
            else:
                controller.start()

        assert controller.status().running is False
        assert http_service.running is False
        assert http_service.website_enabled is False
        assert http_service.website_index_path is None

        website_index.write_bytes(website_content)

        controller.start()

        assert http_service.website_enabled is False

        status, body = request_controller_http(
            http_service,
            "/",
        )

        assert status == 200
        assert website_content not in body

        status, body = request_controller_http(
            http_service,
            "/public.txt",
        )

        assert status == 404
        assert static_content not in body

        assert request_controller_http(
            http_service,
            "/health",
        ) == (200, b"OK")

    finally:
        controller.stop()


@pytest.mark.parametrize(
    "already_authorized",
    [False, True],
)
def test_application_controller_ignores_unauthorized_website_settings_changes(
    tmp_path,
    already_authorized,
):
    authorized_index = tmp_path / "authorized.html"
    authorized_content = b"<html><body>Authorized website</body></html>"
    authorized_index.write_bytes(authorized_content)

    unauthorized_index = tmp_path / "unauthorized.html"
    unauthorized_content = b"<html><body>Unauthorized website</body></html>"
    unauthorized_index.write_bytes(unauthorized_content)

    context, http_service = build_context_with_http()
    controller = ApplicationController(context)

    try:
        if already_authorized:
            controller.configure_onion_website(
                enabled=True,
                index_path=str(authorized_index),
            )

        controller.start()

        context.settings.tor.onion_website_enabled = True
        context.settings.tor.onion_website_index_path = str(
            unauthorized_index
        )

        controller.restart()

        assert http_service.website_enabled is already_authorized

        status, body = request_controller_http(
            http_service,
            "/",
        )

        assert status == 200
        assert unauthorized_content not in body

        if already_authorized:
            assert body == authorized_content

            assert http_service.website_index_path == str(
                authorized_index
            )
        else:
            assert authorized_content not in body
            assert http_service.website_index_path is None

    finally:
        controller.stop()


@pytest.mark.parametrize(
    "scenario",
    [
        "refused",
        "accepted",
        "save-error",
        "callback-error",
    ],
)
def test_application_controller_integrated_website_lifecycle(
    tmp_path,
    monkeypatch,
    scenario,
):
    accepted = scenario == "accepted"
    from types import SimpleNamespace

    from garlicsmtp.application.view_model import (
        ApplicationViewModel,
    )
    from garlicsmtp.gui.onion_page_preferences import (
        OnionPagePreferences,
    )
    from garlicsmtp.gui.tk_onion_page_section import (
        OnionPageSection,
    )

    import garlicsmtp.gui.tk_onion_page_section as module

    settings_path = tmp_path / "settings.toml"

    settings_path.write_text(
        "[tor]\n"
        "onion_custom_page_enabled = false\n"
        'onion_custom_page_path = ""\n'
        "onion_website_enabled = false\n"
        'onion_website_index_path = ""\n',
        encoding="utf-8",
    )

    original_settings = settings_path.read_bytes()

    website_directory = tmp_path / "website"
    website_directory.mkdir()

    website_index = website_directory / "index.html"
    website_content = (
        b"<html><body>Integrated website</body></html>"
    )
    website_index.write_bytes(website_content)

    static_file = website_directory / "public.txt"
    static_content = b"Integrated static content"
    static_file.write_bytes(static_content)

    relative_path = "website/index.html"

    preferences = OnionPagePreferences(settings_path)

    context, http_service = build_context_with_http()

    custom_html = (
        "<html><body><p>"
        "Integrated custom Onion presence"
        "</p></body></html>"
    )

    http_service.custom_page_enabled = True
    http_service.custom_html = custom_html

    controller = ApplicationController(context)
    view_model = ApplicationViewModel(controller)

    section = OnionPageSection.__new__(
        OnionPageSection
    )

    section.preferences = preferences
    section._preferences_load_failed = False

    section.on_website_configuration_saved = (
        view_model.configure_onion_website
    )

    selection = {
        "enabled": True,
    }

    section.enabled_var = SimpleNamespace(
        get=lambda: False
    )

    section.html_path_var = SimpleNamespace(
        get=lambda: ""
    )

    section.website_enabled_var = SimpleNamespace(
        get=lambda: selection["enabled"]
    )

    section.website_html_path_var = SimpleNamespace(
        get=lambda: relative_path
    )

    dialogs = []

    def confirm(*args, **kwargs):
        dialogs.append("confirm")
        return scenario != "refused"

    if scenario == "save-error":
        def fail_save(**kwargs):
            raise OSError("Configuration write failed")

        monkeypatch.setattr(
            preferences,
            "save_combined",
            fail_save,
        )

    if scenario == "callback-error":
        original_callback = (
            section.on_website_configuration_saved
        )

        def fail_callback(**kwargs):
            website_index.unlink()

            try:
                original_callback(**kwargs)
            finally:
                website_index.write_bytes(
                    website_content
                )

        section.on_website_configuration_saved = (
            fail_callback
        )

    monkeypatch.setattr(
        module.messagebox,
        "askyesno",
        confirm,
    )

    monkeypatch.setattr(
        module.messagebox,
        "showinfo",
        lambda *args, **kwargs: dialogs.append("success"),
    )

    monkeypatch.setattr(
        module.messagebox,
        "showerror",
        lambda *args, **kwargs: dialogs.append("error"),
    )

    def assert_website_mode(enabled):
        assert http_service.running is True
        assert http_service.website_enabled is enabled

        status, body = request_controller_http(
            http_service,
            "/",
        )

        assert status == 200

        if enabled:
            assert body == website_content

            assert request_controller_http(
                http_service,
                "/public.txt",
            ) == (200, static_content)

            assert http_service.website_index_path == str(
                website_index
            )

        else:
            assert body == custom_html.encode("utf-8")
            assert website_content not in body

            status, body = request_controller_http(
                http_service,
                "/public.txt",
            )

            assert status == 404
            assert static_content not in body

        assert request_controller_http(
            http_service,
            "/health",
        ) == (200, b"OK")

    try:
        controller.start()

        assert_website_mode(False)

        section._on_save()

        if scenario == "accepted":
            assert dialogs == [
                "confirm",
                "success",
            ]

            assert preferences.load_website() == (
                True,
                relative_path,
            )

        elif scenario == "callback-error":
            assert dialogs == [
                "confirm",
                "error",
            ]

            assert preferences.load_website() == (
                True,
                relative_path,
            )

            assert website_index.is_file()

        else:
            expected_dialogs = (
                ["confirm"]
                if scenario == "refused"
                else ["confirm", "error"]
            )

            assert dialogs == expected_dialogs

            assert (
                settings_path.read_bytes()
                == original_settings
            )

            assert preferences.load_website() == (
                False,
                "",
            )

        # Saving must not restart the runtime.
        assert_website_mode(False)

        assert [
            event.message
            for event in context.event_log.snapshot()
        ] == ["Application started"]

        controller.restart()

        assert_website_mode(accepted)

        if accepted:
            # Disable without requiring another confirmation.
            dialogs.clear()
            selection["enabled"] = False

            section._on_save()

            assert dialogs == ["success"]

            assert preferences.load_website() == (
                False,
                relative_path,
            )

            # The change takes effect only after restart.
            assert_website_mode(True)

            controller.restart()

            assert_website_mode(False)

            # An external configuration change must not
            # authorize publication.
            preferences.save_website(
                enabled=True,
                html_path=relative_path,
            )

            assert preferences.load_website() == (
                True,
                relative_path,
            )

            controller.restart()

            assert_website_mode(False)

        if accepted:
            dialogs.clear()
            selection["enabled"] = True

            section._on_save()

            assert dialogs == [
                "confirm",
                "success",
            ]

            controller.restart()

            assert_website_mode(True)

            controller.stop()

            assert http_service.running is False

            assert preferences.load_website() == (
                True,
                relative_path,
            )

            new_controller = ApplicationController(
                context
            )

            try:
                new_controller.start()

                assert_website_mode(False)

                assert preferences.load_website() == (
                    True,
                    relative_path,
                )

            finally:
                new_controller.stop()

            assert http_service.running is False

    finally:
        controller.stop()

    assert website_index.read_bytes() == website_content
    assert static_file.read_bytes() == static_content


def test_application_controller_preserves_authorized_website_root(
    tmp_path,
):
    public_root = tmp_path / "public"
    public_root.mkdir()

    private_root = tmp_path / "private"
    private_root.mkdir()

    public_content = (
        b"<html><body>Authorized website</body></html>"
    )

    private_content = (
        b"<html><body>Confidential website</body></html>"
    )

    (public_root / "index.html").write_bytes(
        public_content
    )

    (private_root / "index.html").write_bytes(
        private_content
    )

    private_file = private_root / "secret.txt"
    private_file.write_bytes(
        b"Synthetic confidential content"
    )

    website_link = tmp_path / "website"

    website_link.symlink_to(
        public_root,
        target_is_directory=True,
    )

    context, http_service = build_context_with_http()
    controller = ApplicationController(context)

    try:
        controller.configure_onion_website(
            enabled=True,
            index_path=str(
                website_link / "index.html"
            ),
        )

        controller.start()

        assert request_controller_http(
            http_service,
            "/",
        ) == (200, public_content)

        website_link.unlink()

        website_link.symlink_to(
            private_root,
            target_is_directory=True,
        )

        controller.restart()

        assert request_controller_http(
            http_service,
            "/",
        ) == (200, public_content)

        status, body = request_controller_http(
            http_service,
            "/secret.txt",
        )

        assert status == 404
        assert private_file.read_bytes() not in body

        assert request_controller_http(
            http_service,
            "/health",
        ) == (200, b"OK")

    finally:
        controller.stop()


@pytest.mark.parametrize(
    "location",
    [
        "application-root",
        "application-child",
        "application-parent",
    ],
)
def test_application_controller_rejects_website_overlapping_application_data(
    tmp_path,
    location,
):
    application_root = tmp_path / "garlicsmtp"
    application_root.mkdir()

    data_directory = application_root / "data"
    data_directory.mkdir()

    directories = {
        "application-root": application_root,
        "application-child": data_directory,
        "application-parent": tmp_path,
    }

    website_index = (
        directories[location] / "index.html"
    )

    website_index.write_bytes(
        b"<html><body>Test website</body></html>"
    )

    context, http_service = build_context_with_http()

    context.paths = ApplicationPaths(
        root_dir=application_root,
    )

    controller = ApplicationController(context)

    with pytest.raises(ValueError):
        controller.configure_onion_website(
            enabled=True,
            index_path=str(website_index),
        )

    assert http_service.running is False
    assert http_service.website_enabled is False


@pytest.mark.parametrize(
    "scenario,allowed",
    [
        ("application-symlink", False),
        ("independent-directory", True),
        ("similar-prefix", True),
        ("independent-symlink", True),
    ],
)
def test_application_controller_website_application_data_boundaries(
    tmp_path,
    scenario,
    allowed,
):
    application_root = tmp_path / "garlicsmtp"
    application_root.mkdir()

    public_root = tmp_path / "website"
    public_root.mkdir()

    similar_root = tmp_path / "garlicsmtp-public"
    similar_root.mkdir()

    content = b"<html><body>Test website</body></html>"

    for directory in (
        application_root,
        public_root,
        similar_root,
    ):
        (directory / "index.html").write_bytes(content)

    application_link = tmp_path / "application-link"
    application_link.symlink_to(
        application_root,
        target_is_directory=True,
    )

    public_link = tmp_path / "public-link"
    public_link.symlink_to(
        public_root,
        target_is_directory=True,
    )

    directories = {
        "application-symlink": application_link,
        "independent-directory": public_root,
        "similar-prefix": similar_root,
        "independent-symlink": public_link,
    }

    website_index = (
        directories[scenario] / "index.html"
    )

    context, http_service = build_context_with_http()

    context.paths = ApplicationPaths(
        root_dir=application_root,
    )

    controller = ApplicationController(context)

    try:
        if allowed:
            controller.configure_onion_website(
                enabled=True,
                index_path=str(website_index),
            )
        else:
            with pytest.raises(ValueError):
                controller.configure_onion_website(
                    enabled=True,
                    index_path=str(website_index),
                )

        controller.start()

        assert http_service.website_enabled is allowed

        status, body = request_controller_http(
            http_service,
            "/",
        )

        assert status == 200

        if allowed:
            assert body == content
        else:
            assert content not in body

        assert request_controller_http(
            http_service,
            "/health",
        ) == (200, b"OK")

    finally:
        controller.stop()