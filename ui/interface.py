import tkinter as tk
from tkinter import messagebox, ttk

from services import cycle_manager, pond_manager
from services.expense_manager import ExpenseManager


class CostLensUI:
    """Antarmuka desktop untuk mengelola kolam, siklus, dan pengeluaran."""

    PAGE_CONFIG = {
        "ponds": {
            "title": "Data Kolam",
            "columns": {
                "id_kolam": "ID Kolam",
                "nama_kolam": "Nama Kolam",
                "luas": "Luas (m²)",
                "kapasitas": "Kapasitas",
                "keterangan": "Keterangan",
            },
            "sort_options": {
                "Nama Kolam": "nama_kolam",
                "Luas": "luas",
                "Kapasitas": "kapasitas",
            },
        },
        "cycles": {
            "title": "Siklus Budidaya",
            "columns": {
                "id_siklus": "ID Siklus",
                "id_kolam": "ID Kolam",
                "nama_siklus": "Nama Siklus",
                "tanggal_mulai": "Mulai",
                "tanggal_selesai": "Selesai",
                "status": "Status",
                "keterangan": "Keterangan",
            },
            "sort_options": {
                "Nama Siklus": "nama_siklus",
                "Tanggal Mulai": "tanggal_mulai",
                "Status": "status",
            },
        },
        "expenses": {
            "title": "Pengeluaran",
            "columns": {
                "id": "ID",
                "id_siklus": "ID Siklus",
                "nama": "Nama",
                "kategori": "Kategori",
                "tanggal": "Tanggal",
                "jumlah": "Jumlah",
                "satuan": "Satuan",
                "harga_satuan": "Harga Satuan",
                "total": "Total",
                "keterangan": "Keterangan",
            },
            "sort_options": {
                "Nama": "nama",
                "Kategori": "kategori",
                "Tanggal": "tanggal",
                "Total": "total",
            },
        },
    }

    def __init__(self, root):
        self.root = root
        self.root.title("CostLens — Manajemen Biaya Budidaya")
        self.root.geometry("1180x740")
        self.root.minsize(900, 600)
        self.root.configure(bg="#f4f7fb")

        self.expenses = ExpenseManager()
        self.current_page = "dashboard"
        self.search_var = tk.StringVar()
        self.sort_var = tk.StringVar()
        self.order_var = tk.StringVar(value="asc")
        self.category_var = tk.StringVar(value="Semua")
        self.cycle_filter_var = tk.StringVar(value="Semua")
        self.status_var = tk.StringVar(value="Semua")
        self.min_total_var = tk.StringVar()
        self.max_total_var = tk.StringVar()
        self.tree = None
        self.records = []
        self.nav_buttons = {}

        self._configure_style()
        self._build_shell()
        self.show_page("dashboard")

    def _configure_style(self):
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 9))
        style.configure(
            "Treeview.Heading", font=("Segoe UI", 9, "bold"), padding=(8, 8)
        )
        style.configure("TCombobox", padding=5)

    def _build_shell(self):
        shell = tk.Frame(self.root, bg="#f4f7fb")
        shell.pack(fill="both", expand=True)

        sidebar = tk.Frame(shell, bg="#14243a", width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="CostLens",
            bg="#14243a",
            fg="white",
            font=("Segoe UI", 21, "bold"),
            anchor="w",
            padx=22,
            pady=24,
        ).pack(fill="x")
        tk.Label(
            sidebar,
            text="MANAJEMEN BUDIDAYA",
            bg="#14243a",
            fg="#8fa3bd",
            font=("Segoe UI", 8, "bold"),
            anchor="w",
            padx=24,
            pady=0,
        ).pack(fill="x")

        navigation = [
            ("dashboard", "Dashboard"),
            ("ponds", "Data Kolam"),
            ("cycles", "Siklus Budidaya"),
            ("expenses", "Pengeluaran"),
        ]
        for page, label in navigation:
            button = tk.Button(
                sidebar,
                text=label,
                command=lambda selected=page: self.show_page(selected),
                bg="#14243a",
                fg="#d5dfeb",
                activebackground="#223b59",
                activeforeground="white",
                relief="flat",
                borderwidth=0,
                font=("Segoe UI", 10),
                anchor="w",
                padx=24,
                pady=13,
                cursor="hand2",
            )
            button.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[page] = button

        self.content = tk.Frame(shell, bg="#f4f7fb")
        self.content.pack(side="left", fill="both", expand=True)

    def show_page(self, page):
        self.current_page = page
        for key, button in self.nav_buttons.items():
            button.configure(
                bg="#29486b" if key == page else "#14243a",
                fg="white" if key == page else "#d5dfeb",
            )

        for child in self.content.winfo_children():
            child.destroy()

        if page == "dashboard":
            self._build_dashboard()
        else:
            self._build_records_page(page)

    def _page_header(self, title, subtitle):
        header = tk.Frame(self.content, bg="#f4f7fb")
        header.pack(fill="x", padx=28, pady=(24, 16))
        tk.Label(
            header,
            text=title,
            bg="#f4f7fb",
            fg="#14243a",
            font=("Segoe UI", 21, "bold"),
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            header,
            text=subtitle,
            bg="#f4f7fb",
            fg="#718096",
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill="x", pady=(4, 0))

    def _build_dashboard(self):
        self._page_header(
            "Dashboard",
            "Ringkasan kondisi kolam, siklus budidaya, dan biaya operasional.",
        )
        ponds = pond_manager.tampilkan_kolam()
        cycles = cycle_manager.tampilkan_siklus()
        expenses = self.expenses.tampilkan_pengeluaran()
        total_expense = self.expenses.hitung_total(
            *(item.get("total", 0) for item in expenses)
        )
        active_cycles = sum(
            1 for cycle in cycles if cycle.get("status") == "Aktif"
        )

        cards = tk.Frame(self.content, bg="#f4f7fb")
        cards.pack(fill="x", padx=20)
        self._summary_card(cards, "Total Pengeluaran", self._currency(total_expense), "#176b5b")
        self._summary_card(cards, "Jumlah Kolam", str(len(ponds)), "#285e9b")
        self._summary_card(cards, "Siklus Aktif", str(active_cycles), "#a4631b")
        self._summary_card(cards, "Transaksi", str(len(expenses)), "#7046a1")

        section = tk.Frame(self.content, bg="white", highlightbackground="#e2e8f0", highlightthickness=1)
        section.pack(fill="both", expand=True, padx=28, pady=(22, 28))
        tk.Label(
            section,
            text="Pengeluaran Terbaru",
            bg="white",
            fg="#14243a",
            font=("Segoe UI", 12, "bold"),
            anchor="w",
        ).pack(fill="x", padx=18, pady=(16, 10))
        columns = ("id", "tanggal", "nama", "kategori", "total")
        tree = ttk.Treeview(section, columns=columns, show="headings", height=10)
        for key, label in zip(
            columns, ("ID", "Tanggal", "Nama", "Kategori", "Total")
        ):
            tree.heading(key, text=label)
            tree.column(key, width=120 if key != "nama" else 260, anchor="w")
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        for item in sorted(
            expenses, key=lambda row: row.get("tanggal", ""), reverse=True
        )[:10]:
            tree.insert(
                "",
                "end",
                values=(
                    item.get("id", ""),
                    item.get("tanggal", ""),
                    item.get("nama", ""),
                    item.get("kategori", ""),
                    self._currency(item.get("total", 0)),
                ),
            )

    def _summary_card(self, parent, label, value, accent):
        card = tk.Frame(parent, bg="white", highlightbackground="#e2e8f0", highlightthickness=1)
        card.pack(side="left", fill="x", expand=True, padx=8, pady=4)
        tk.Frame(card, bg=accent, height=4).pack(fill="x")
        tk.Label(
            card, text=label, bg="white", fg="#718096",
            font=("Segoe UI", 9), anchor="w"
        ).pack(fill="x", padx=16, pady=(14, 4))
        tk.Label(
            card, text=value, bg="white", fg="#14243a",
            font=("Segoe UI", 18, "bold"), anchor="w"
        ).pack(fill="x", padx=16, pady=(0, 16))

    def _build_records_page(self, page):
        config = self.PAGE_CONFIG[page]
        self._page_header(
            config["title"],
            "Cari, urutkan, saring, dan kelola data CostLens.",
        )
        self.search_var.set("")
        self.sort_var.set(next(iter(config["sort_options"])))
        self.order_var.set("asc")
        self.status_var.set("Semua")
        self.category_var.set("Semua")
        self.cycle_filter_var.set("Semua")
        self.min_total_var.set("")
        self.max_total_var.set("")

        controls = tk.Frame(self.content, bg="#f4f7fb")
        controls.pack(fill="x", padx=28, pady=(0, 12))
        tk.Label(controls, text="Cari", bg="#f4f7fb", fg="#526174").pack(side="left")
        search = ttk.Entry(controls, textvariable=self.search_var, width=24)
        search.pack(side="left", padx=(7, 12))
        search.bind("<KeyRelease>", lambda _event: self.refresh_records())

        tk.Label(controls, text="Urutkan", bg="#f4f7fb", fg="#526174").pack(side="left")
        ttk.Combobox(
            controls,
            textvariable=self.sort_var,
            values=list(config["sort_options"]),
            state="readonly",
            width=15,
        ).pack(side="left", padx=(7, 8))
        ttk.Combobox(
            controls,
            textvariable=self.order_var,
            values=("asc", "desc"),
            state="readonly",
            width=7,
        ).pack(side="left", padx=(0, 10))

        if page == "expenses":
            filters = tk.Frame(self.content, bg="#f4f7fb")
            filters.pack(fill="x", padx=28, pady=(0, 12))
            self._expense_filters(filters)
            ttk.Button(filters, text="Terapkan", command=self.refresh_records).pack(
                side="left"
            )
        elif page == "cycles":
            tk.Label(controls, text="Status", bg="#f4f7fb", fg="#526174").pack(
                side="left", padx=(4, 5)
            )
            status_filter = ttk.Combobox(
                controls,
                textvariable=self.status_var,
                values=("Semua", "Aktif", "Selesai"),
                state="readonly",
                width=10,
            )
            status_filter.pack(side="left", padx=(0, 8))
            status_filter.bind("<<ComboboxSelected>>", lambda _event: self.refresh_records())

            ttk.Button(controls, text="Terapkan", command=self.refresh_records).pack(
                side="left"
            )
        else:
            ttk.Button(controls, text="Terapkan", command=self.refresh_records).pack(
                side="left"
            )

        actions = tk.Frame(self.content, bg="#f4f7fb")
        actions.pack(fill="x", padx=28, pady=(0, 10))
        ttk.Button(actions, text="Tambah", command=lambda: self.add_record(page)).pack(
            side="left", padx=(0, 7)
        )
        ttk.Button(actions, text="Ubah", command=lambda: self.edit_record(page)).pack(
            side="left", padx=7
        )
        ttk.Button(actions, text="Hapus", command=lambda: self.delete_record(page)).pack(
            side="left", padx=7
        )
        if page == "cycles":
            ttk.Button(
                actions,
                text="Selesaikan Siklus",
                command=self.finish_cycle,
            ).pack(side="left", padx=7)

        table_frame = tk.Frame(
            self.content, bg="white",
            highlightbackground="#e2e8f0", highlightthickness=1
        )
        table_frame.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        columns = tuple(config["columns"])
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )
        for key, label in config["columns"].items():
            self.tree.heading(
                key,
                text=label,
                command=lambda column=key: self._sort_by_heading(page, column),
            )
            width = 105 if key.startswith("id") else 140
            if key in ("nama", "nama_kolam", "nama_siklus", "keterangan"):
                width = 185
            self.tree.column(key, width=width, minwidth=80, anchor="w")
        vertical = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        horizontal = ttk.Scrollbar(
            table_frame, orient="horizontal", command=self.tree.xview
        )
        self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.tree.grid(row=0, column=0, sticky="nsew", padx=(10, 0), pady=(10, 0))
        vertical.grid(row=0, column=1, sticky="ns", padx=(0, 10), pady=(10, 0))
        horizontal.grid(row=1, column=0, sticky="ew", padx=(10, 0), pady=(0, 10))
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        self.refresh_records()

    def _expense_filters(self, parent):
        categories = sorted(
            {item.get("kategori", "") for item in self.expenses.data if item.get("kategori")}
        )
        cycles = cycle_manager.tampilkan_siklus()
        tk.Label(parent, text="Kategori", bg="#f4f7fb", fg="#526174").pack(
            side="left", padx=(10, 5)
        )
        category = ttk.Combobox(
            parent,
            textvariable=self.category_var,
            values=("Semua", *categories),
            state="readonly",
            width=12,
        )
        category.pack(side="left", padx=(0, 8))
        category.bind("<<ComboboxSelected>>", lambda _event: self.refresh_records())

        tk.Label(parent, text="Siklus", bg="#f4f7fb", fg="#526174").pack(
            side="left", padx=(2, 5)
        )
        cycle = ttk.Combobox(
            parent,
            textvariable=self.cycle_filter_var,
            values=("Semua", *(item["id_siklus"] for item in cycles)),
            state="readonly",
            width=10,
        )
        cycle.pack(side="left", padx=(0, 8))
        cycle.bind("<<ComboboxSelected>>", lambda _event: self.refresh_records())

        tk.Label(parent, text="Total", bg="#f4f7fb", fg="#526174").pack(
            side="left", padx=(2, 4)
        )
        ttk.Entry(parent, textvariable=self.min_total_var, width=8).pack(side="left")
        tk.Label(parent, text="–", bg="#f4f7fb", fg="#526174").pack(side="left", padx=3)
        ttk.Entry(parent, textvariable=self.max_total_var, width=8).pack(
            side="left", padx=(0, 8)
        )

    def _sort_by_heading(self, page, column):
        config = self.PAGE_CONFIG[page]
        for label, key in config["sort_options"].items():
            if key == column:
                if self.sort_var.get() == label:
                    self.order_var.set("desc" if self.order_var.get() == "asc" else "asc")
                else:
                    self.sort_var.set(label)
                    self.order_var.set("asc")
                self.refresh_records()
                return

    def refresh_records(self):
        if self.tree is None or self.current_page not in self.PAGE_CONFIG:
            return
        page = self.current_page
        config = self.PAGE_CONFIG[page]
        if page == "ponds":
            records = pond_manager.tampilkan_kolam()
            query = self.search_var.get().strip().lower()
            if query:
                records = [
                    record for record in records
                    if any(query in str(value).lower() for value in record.values())
                ]
            sort_key = config["sort_options"].get(self.sort_var.get(), "nama_kolam")
            records = sorted(
                records,
                key=lambda record: self._sort_value(record.get(sort_key, "")),
                reverse=self.order_var.get() == "desc",
            )
        elif page == "cycles":
            records = cycle_manager.tampilkan_siklus()
            query = self.search_var.get().strip().lower()
            if query:
                records = [
                    record for record in records
                    if any(query in str(value).lower() for value in record.values())
                ]
            if self.status_var.get() != "Semua":
                records = [
                    record for record in records
                    if record.get("status") == self.status_var.get()
                ]
            sort_key = config["sort_options"].get(self.sort_var.get(), "nama_siklus")
            records = sorted(
                records,
                key=lambda record: self._sort_value(record.get(sort_key, "")),
                reverse=self.order_var.get() == "desc",
            )
        else:
            self.expenses = ExpenseManager()
            filters = {}
            if self.category_var.get() != "Semua":
                filters["kategori"] = self.category_var.get()
            if self.cycle_filter_var.get() != "Semua":
                filters["id_siklus"] = self.cycle_filter_var.get()
            if self.min_total_var.get().strip():
                filters["min_total"] = self.min_total_var.get().strip()
            if self.max_total_var.get().strip():
                filters["max_total"] = self.max_total_var.get().strip()
            try:
                records = self.expenses.filter_pengeluaran(**filters)
            except ValueError as error:
                messagebox.showerror(
                    "Filter tidak valid", str(error), parent=self.root
                )
                return
            query = self.search_var.get().strip()
            if query:
                matching_ids = {
                    record["id"] for record in self.expenses.cari_pengeluaran(query)
                }
                records = [record for record in records if record["id"] in matching_ids]
            sort_key = config["sort_options"].get(self.sort_var.get(), "tanggal")
            records = self._sort_expenses(records, sort_key, self.order_var.get())

        self.records = records
        for item in self.tree.get_children():
            self.tree.delete(item)
        for record in records:
            values = [record.get(key, "") for key in config["columns"]]
            if page == "expenses":
                values[list(config["columns"]).index("total")] = self._currency(
                    record.get("total", 0)
                )
                price_index = list(config["columns"]).index("harga_satuan")
                values[price_index] = self._currency(record.get("harga_satuan", 0))
            self.tree.insert("", "end", values=values)

    def _sort_expenses(self, records, key, order):
        sorted_records = self.expenses.urutkan_pengeluaran(key, order)
        included = {record["id"] for record in records}
        return [record for record in sorted_records if record["id"] in included]

    @staticmethod
    def _sort_value(value):
        try:
            return (0, float(value))
        except (TypeError, ValueError):
            return (1, str(value).lower())

    def _selected_record(self, page):
        selected = self.tree.selection() if self.tree is not None else ()
        if not selected:
            messagebox.showwarning("Pilih data", "Pilih satu baris data terlebih dahulu.", parent=self.root)
            return None
        identifier = self.tree.item(selected[0], "values")[0]
        id_key = {"ponds": "id_kolam", "cycles": "id_siklus", "expenses": "id"}[page]
        for record in self.records:
            if record.get(id_key) == identifier:
                return record
        messagebox.showerror("Data tidak ditemukan", "Muat ulang daftar lalu coba lagi.", parent=self.root)
        return None

    def add_record(self, page):
        if page == "ponds":
            fields = [
                ("Nama Kolam", "nama_kolam", ""),
                ("Luas (m²)", "luas", ""),
                ("Kapasitas", "kapasitas", ""),
                ("Keterangan", "keterangan", ""),
            ]
        elif page == "cycles":
            pond_ids = [pond["id_kolam"] for pond in pond_manager.tampilkan_kolam()]
            fields = [
                ("ID Kolam", "id_kolam", pond_ids[0] if pond_ids else "", pond_ids),
                ("Nama Siklus", "nama_siklus", ""),
                ("Tanggal Mulai (YYYY-MM-DD)", "tanggal_mulai", ""),
                ("Keterangan", "keterangan", ""),
            ]
        else:
            cycles = [cycle["id_siklus"] for cycle in cycle_manager.tampilkan_siklus()]
            fields = [
                ("ID Siklus", "id_siklus", cycles[0] if cycles else "", cycles),
                ("Nama Pengeluaran", "nama", ""),
                ("Kategori", "kategori", ""),
                ("Tanggal (YYYY-MM-DD)", "tanggal", ""),
                ("Jumlah", "jumlah", ""),
                ("Satuan", "satuan", ""),
                ("Harga Satuan", "harga_satuan", ""),
                ("Keterangan", "keterangan", ""),
            ]
        values = self._form_dialog("Tambah " + self.PAGE_CONFIG[page]["title"], fields)
        if values is None:
            return

        def save():
            if page == "ponds":
                return pond_manager.tambah_kolam(**values)
            if page == "cycles":
                return cycle_manager.tambah_siklus(**values)
            return self.expenses.tambah_pengeluaran(**values)

        self._perform(save, "Data berhasil ditambahkan.")

    def edit_record(self, page):
        record = self._selected_record(page)
        if record is None:
            return
        if page == "ponds":
            fields = [
                ("Nama Kolam", "nama_kolam", record.get("nama_kolam", "")),
                ("Luas (m²)", "luas", record.get("luas", "")),
                ("Kapasitas", "kapasitas", record.get("kapasitas", "")),
                ("Keterangan", "keterangan", record.get("keterangan", "")),
            ]
        elif page == "cycles":
            fields = [
                ("Nama Siklus", "nama_siklus", record.get("nama_siklus", "")),
                ("Keterangan", "keterangan", record.get("keterangan", "")),
            ]
        else:
            cycles = [cycle["id_siklus"] for cycle in cycle_manager.tampilkan_siklus()]
            fields = [
                ("ID Siklus", "id_siklus", record.get("id_siklus", ""), cycles),
                ("Nama Pengeluaran", "nama", record.get("nama", "")),
                ("Kategori", "kategori", record.get("kategori", "")),
                ("Tanggal (YYYY-MM-DD)", "tanggal", record.get("tanggal", "")),
                ("Jumlah", "jumlah", record.get("jumlah", "")),
                ("Satuan", "satuan", record.get("satuan", "")),
                ("Harga Satuan", "harga_satuan", record.get("harga_satuan", "")),
                ("Keterangan", "keterangan", record.get("keterangan", "")),
            ]
        values = self._form_dialog("Ubah " + self.PAGE_CONFIG[page]["title"], fields)
        if values is None:
            return

        def save():
            if page == "ponds":
                result = pond_manager.ubah_kolam(record["id_kolam"], **values)
                if not result:
                    raise ValueError("Data kolam tidak ditemukan.")
                return result
            if page == "cycles":
                return cycle_manager.ubah_siklus(record["id_siklus"], **values)
            return self.expenses.ubah_pengeluaran(record["id"], **values)

        self._perform(save, "Data berhasil diperbarui.")

    def delete_record(self, page):
        record = self._selected_record(page)
        if record is None:
            return
        if not messagebox.askyesno(
            "Konfirmasi hapus",
            "Hapus data yang dipilih? Tindakan ini tidak dapat dibatalkan.",
            parent=self.root,
        ):
            return

        def delete():
            if page == "ponds":
                result = pond_manager.hapus_kolam(record["id_kolam"])
                if not result:
                    raise ValueError("Data kolam tidak ditemukan.")
                return result
            if page == "cycles":
                result = cycle_manager.hapus_siklus(record["id_siklus"])
                if not result:
                    raise ValueError("Data siklus tidak ditemukan.")
                return result
            return self.expenses.hapus_pengeluaran(record["id"])

        self._perform(delete, "Data berhasil dihapus.")

    def finish_cycle(self):
        record = self._selected_record("cycles")
        if record is None:
            return
        if record.get("status") != "Aktif":
            messagebox.showwarning(
                "Siklus selesai", "Siklus yang dipilih sudah selesai.", parent=self.root
            )
            return
        fields = [("Tanggal Selesai (YYYY-MM-DD)", "tanggal_selesai", "")]
        values = self._form_dialog("Selesaikan Siklus", fields)
        if values is None:
            return
        self._perform(
            lambda: cycle_manager.selesaikan_siklus(
                record["id_siklus"], values["tanggal_selesai"]
            ),
            "Siklus berhasil diselesaikan.",
        )

    def _form_dialog(self, title, fields):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.transient(self.root)
        dialog.resizable(False, False)
        dialog.configure(bg="white")
        result = {}
        widgets = {}
        body = tk.Frame(dialog, bg="white")
        body.pack(fill="both", expand=True, padx=20, pady=18)

        for row, field in enumerate(fields):
            label, key, initial = field[:3]
            choices = field[3] if len(field) == 4 else None
            tk.Label(
                body, text=label, bg="white", fg="#394b60",
                font=("Segoe UI", 9), anchor="w"
            ).grid(row=row, column=0, sticky="w", padx=(0, 14), pady=6)
            if choices is not None:
                widget = ttk.Combobox(
                    body, values=choices, state="readonly" if choices else "normal",
                    width=34
                )
                if choices:
                    widget.set(initial if initial in choices else choices[0])
            else:
                widget = ttk.Entry(body, width=37)
                widget.insert(0, str(initial))
            widget.grid(row=row, column=1, sticky="ew", pady=6)
            widgets[key] = widget

        buttons = tk.Frame(body, bg="white")
        buttons.grid(row=len(fields), column=0, columnspan=2, sticky="e", pady=(14, 0))

        def submit():
            for key, widget in widgets.items():
                result[key] = widget.get().strip()
            dialog.destroy()

        ttk.Button(buttons, text="Batal", command=dialog.destroy).pack(
            side="right", padx=(8, 0)
        )
        ttk.Button(buttons, text="Simpan", command=submit).pack(side="right")
        dialog.bind("<Escape>", lambda _event: dialog.destroy())
        dialog.grab_set()
        self.root.wait_window(dialog)
        return result if result else None

    def _perform(self, operation, success_message):
        try:
            result = operation()
            if result is False:
                raise OSError("Perubahan tidak berhasil disimpan.")
        except (ValueError, OSError) as error:
            messagebox.showerror("Tidak dapat menyimpan", str(error), parent=self.root)
            return
        messagebox.showinfo("CostLens", success_message, parent=self.root)
        self.show_page(self.current_page)

    def _currency(self, value):
        try:
            amount = float(value)
        except (TypeError, ValueError):
            return str(value)
        return "Rp {:,.0f}".format(amount).replace(",", ".")


def main():
    root = tk.Tk()
    CostLensUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
