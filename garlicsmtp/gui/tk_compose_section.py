# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
import queue
import threading

from garlicsmtp.smtp.mime import (
    MimeAttachment,
)
from garlicsmtp.application.compose_view_model import (
    ComposeViewModel,
)
from garlicsmtp.gui.tk_dashboard_widgets import (
    DashboardCard,
)


class ComposeSection(DashboardCard):

    def __init__(
        self,
        master,
        *,
        view_model: ComposeViewModel,
        contacts_view_model=None,
    ) -> None:
        super().__init__(
            master,
            title="Compose",
        )

        self.view_model = view_model
        self.contacts_view_model = contacts_view_model
        self._send_results = queue.Queue()
        self._send_in_progress = False
        self._send_poll_id = None

        form = ttk.Frame(
            self.content,
            style="Garlic.Card.TFrame",
        )
        form.grid(
            row=0,
            column=0,
            sticky="ew",
        )
        form.columnconfigure(
            1,
            weight=1,
        )

        ttk.Label(
            form,
            text="From",
            style="Garlic.TLabel",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=(0, 12),
            pady=3,
        )

        self.sender_input = ttk.Entry(
            form,
            style="Garlic.TEntry",
        )
        self.sender_input.grid(
            row=0,
            column=1,
            sticky="ew",
            pady=3,
        )

        ttk.Label(
            form,
            text="To",
            style="Garlic.TLabel",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=(0, 12),
            pady=3,
        )

        self.recipient_input = ttk.Entry(
            form,
            style="Garlic.TEntry",
        )
        self.recipient_input.grid(
            row=1,
            column=1,
            sticky="ew",
            pady=3,
        )

        self.recipient_input.bind(
            "<KeyRelease>",
            lambda event: self._update_recipient_contact_label(),
        )

        self.select_contact_button = ttk.Button(
            form,
            text="Select Contact",
            command=self._select_contact,
        )

        self.select_contact_button.grid(
            row=1,
            column=2,
            sticky="w",
            padx=(8, 0),
            pady=3,
        )

        self.recipient_contact_label = ttk.Label(
            form,
            text="",
            style="Garlic.TLabel",
        )
        self.recipient_contact_label.grid(
            row=2,
            column=1,
            sticky="w",
            pady=(0, 3),
        )

        ttk.Label(
            form,
            text="Subject",
            style="Garlic.TLabel",
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=(0, 12),
            pady=3,
        )

        self.subject_input = ttk.Entry(
            form,
            style="Garlic.TEntry",
        )
        self.subject_input.grid(
            row=3,
            column=1,
            sticky="ew",
            pady=3,
        )

        self.body_input = tk.Text(
            self.content,
            height=10,
            wrap="word",
        )
        self.body_input.grid(
            row=1,
            column=0,
            sticky="nsew",
            pady=(8, 8),
        )

        self.attachment_label = ttk.Label(
            self.content,
            text="",
            style="Garlic.TLabel",
        )
        self.attachment_label.grid(
            row=2,
            column=0,
            sticky="w",
            pady=(0, 8),
        )

        actions = ttk.Frame(
            self.content,
            style="Garlic.Card.TFrame",
        )
        actions.grid(
            row=3   ,
            column=0,
            sticky="ew",
        )

        self.send_button = ttk.Button(
            actions,
            text="Send",
            command=self._send_message,
        )
        self.send_button.grid(
            row=0,
            column=0,
            sticky="w",
        )

        self.clear_button = ttk.Button(
            actions,
            text="Clear",
            command=self._clear_fields,
        )
        self.clear_button.grid(
            row=0,
            column=1,
            sticky="w",
            padx=(8, 0),
        )

        self.attach_button = ttk.Button(
            actions,
            text="Attach",
            command=self._select_attachment,
        )
        self.attach_button.grid(
            row=0,
            column=2,
            sticky="w",
            padx=(8, 0),
        )

        self.content.columnconfigure(
            0,
            weight=1,
        )
        self.content.rowconfigure(
            1,
            weight=1,
        )

    def _update_recipient_contact_label(
        self,
    ) -> None:
        """Display the saved contact name for the recipient."""

        recipient = self.recipient_input.get()

        name = None

        if self.contacts_view_model is not None:
            get_contact_name = getattr(
                self.contacts_view_model,
                "get_contact_name",
                None,
            )

            if callable(get_contact_name):
                name = get_contact_name(
                    recipient
                )

        if name is None:
            text = ""
        else:
            text = f"Contatto: {name}"

        self.recipient_contact_label.configure(
            text=text
        )

    def _select_contact(self) -> None:
        """Open the contact selector window."""

        if self.contacts_view_model is None:
            return

        self.contacts_view_model.refresh()

        contact_window = tk.Toplevel(
            self.winfo_toplevel()
        )

        self.contact_search_var = tk.StringVar(
            master=self,
        )

        contact_window.title(
            "Select Contact"
        )

        contact_window.geometry(
            "650x400"
        )

        contact_window.columnconfigure(
            0,
            weight=1,
        )

        contact_window.rowconfigure(
            2,
            weight=1,
        )
        ttk.Label(
            contact_window,
            text="Search",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=10,
            pady=(10, 0),
        )

        self.contact_search_entry = ttk.Entry(
            contact_window,
            textvariable=self.contact_search_var,
        )

        self.contact_search_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=10,
            pady=(0, 5),
        )

        self.contact_selector_tree = ttk.Treeview(
            contact_window,
            columns=(
                "name",
                "onion_address",
            ),
            show="headings",
            selectmode="browse",
        )

        self.contact_selector_tree.heading(
            "name",
            text="Name",
        )

        self.contact_selector_tree.heading(
            "onion_address",
            text="Onion Address",
        )

        self.contact_selector_tree.column(
            "name",
            width=180,
        )

        self.contact_selector_tree.column(
            "onion_address",
            width=400,
        )

        self.contact_selector_tree.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=10,
            pady=10,
        )

        self.contact_selector_tree.bind(
            "<Double-1>",
            lambda event: self._apply_selected_contact(),
        )

        self.contact_search_var.trace_add(
            "write",
            lambda *_args: self._refresh_contact_selector(),
        )

        self._refresh_contact_selector()

        self.use_contact_button = ttk.Button(
            contact_window,
            text="Use Contact",
            command=self._apply_selected_contact,
        )

        self.use_contact_button.grid(
            row=3,
            column=0,
            sticky="e",
            padx=10,
            pady=(0, 10),
        )

    def _refresh_contact_selector(self) -> None:
        for item in self.contact_selector_tree.get_children():
            self.contact_selector_tree.delete(item)

        filter_contacts = getattr(
            self.contacts_view_model,
            "filter_contacts",
            None,
        )

        if callable(filter_contacts):
            contacts = filter_contacts(
                self.contact_search_var.get()
            )
        else:
            contacts = self.contacts_view_model.contacts

        for contact in contacts:
            self.contact_selector_tree.insert(
                "",
                "end",
                iid=str(contact["id"]),
                values=(
                    contact["name"],
                    contact["onion_address"],
                ),
            )

    def _apply_selected_contact(self) -> None:
        """Apply the selected contact to the recipient field."""

        selection = self.contact_selector_tree.selection()

        if not selection:
            return

        contact_id = int(selection[0])

        for contact in self.contacts_view_model.contacts:
            if contact["id"] == contact_id:
                self.set_recipient_from_contact(
                    contact["onion_address"]
                )

                self.contact_selector_tree.winfo_toplevel().destroy()
                return

    def set_recipient_from_contact(
        self,
        email: str,
    ) -> None:
        """Set the recipient using a selected contact."""

        self.recipient_input.delete(
            0,
            tk.END,
        )

        self.recipient_input.insert(
            0,
            email,
        )

        if hasattr(self, "recipient_contact_label"):
            self._update_recipient_contact_label()

    def refresh_view(
        self,
    ) -> None:
        self.sender_input.delete(
            0,
            tk.END,
        )
        self.sender_input.insert(
            0,
            self.view_model.sender,
        )

    def destroy(self) -> None:
        if self._send_poll_id is not None:
            self.after_cancel(
                self._send_poll_id
            )
            self._send_poll_id = None

        super().destroy()

    def _send_message(self) -> None:
        if self._send_in_progress:
            return

        self.view_model.sender = self.sender_input.get()
        self.view_model.recipient = self.recipient_input.get()
        self.view_model.subject = self.subject_input.get()
        self.view_model.body = self.body_input.get(
            "1.0",
            "end-1c",
        )

        self._send_in_progress = True
        self.send_button.configure(state="disabled")
        self.clear_button.configure(state="disabled")
        self.attach_button.configure(state="disabled")

        worker = threading.Thread(
            target=self._send_in_background,
            daemon=True,
        )
        worker.start()

        self._schedule_send_poll()

    def _send_in_background(self) -> None:
        try:
            sent = self.view_model.send()
        except Exception as exc:
            self._send_results.put(("error", str(exc)))
        else:
            self._send_results.put(("result", sent))

    def _schedule_send_poll(self) -> None:
        self._send_poll_id = self.after(
            50,
            self._poll_send_result,
        )

    def _poll_send_result(self) -> None:
        self._send_poll_id = None

        try:
            outcome, value = self._send_results.get_nowait()
        except queue.Empty:
            if self._send_in_progress:
                self._schedule_send_poll()
            return

        self._send_in_progress = False

        self.send_button.configure(state="normal")
        self.clear_button.configure(state="normal")
        self.attach_button.configure(state="normal")

        if outcome == "error":
            messagebox.showerror(
                "GarlicSMTP error",
                f"Failed to send message: {value}",
                parent=self.winfo_toplevel(),
            )
        elif value:
            self._clear_fields()
        else:
            messagebox.showerror(
                "GarlicSMTP error",
                "Message not sent. Delivery was not accepted.",
                parent=self.winfo_toplevel(),
            )

    def _clear_fields(
        self,
    ) -> None:
        self.sender_input.delete(
            0,
            tk.END,
        )
        self.recipient_input.delete(
            0,
            tk.END,
        )
        self.recipient_contact_label.configure(
            text="",
        )
        self.subject_input.delete(
            0,
            tk.END,
        )
        self.body_input.delete(
            "1.0",
            tk.END,
        )

        self.view_model.attachments = []

        self.attachment_label.configure(
            text="",
        )

    def _attach_file(
        self,
        path,
    ) -> None:
        path = Path(path)

        mime_by_suffix = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".pdf": "application/pdf",
            ".txt": "text/plain",
        }

        declared_mime = mime_by_suffix.get(
            path.suffix.lower()
        )

        if declared_mime is None:
            raise ValueError(
                "Unsupported attachment type"
            )

        self.view_model.attachments.append(
            MimeAttachment(
                filename=path.name,
                declared_mime=declared_mime,
                content=path.read_bytes(),
            )
        )

        self.attachment_label.configure(
            text=path.name,
        )

    def _select_attachment(
        self,
    ) -> None:
        path = filedialog.askopenfilename(
            title="Attach file",
            filetypes=[
                (
                    "Supported files",
                    "*.jpg *.jpeg *.png *.pdf *.txt",
                ),
            ],
        )

        if not path:
            return

        self._attach_file(path)
