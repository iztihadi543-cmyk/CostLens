import unittest
from services.expense_manager import ExpenseManager
from utils.validation import validasi_pengeluaran


class TestExpense(unittest.TestCase):

    # Pengujian validasi
    def test_data_valid(self):
        hasil = validasi_pengeluaran(
            "Pakan Lele", "2026-11-18", 10, 15000
        )
        self.assertTrue(hasil)

    def test_nama_kosong(self):
        with self.assertRaises(ValueError):
            validasi_pengeluaran("", "2026-11-18", 10, 15000)

    def test_tanggal_kosong(self):
        with self.assertRaises(ValueError):
            validasi_pengeluaran("Pakan Lele", "", 10, 15000)

    def test_jumlah_nol(self):
        with self.assertRaises(ValueError):
            validasi_pengeluaran("Pakan Lele", "2026-11-18", 0, 15000)

    def test_harga_negatif(self):
        with self.assertRaises(ValueError):
            validasi_pengeluaran("Pakan Lele", "2026-11-18", 10, -15000)

    # Pengujian filter kategori
    def test_filter_kategori(self):
        manager = ExpenseManager()

        manager.data = [
            {"kategori": "Pakan", "id_siklus": "S001", "total": "150000"},
            {"kategori": "Obat", "id_siklus": "S001", "total": "50000"}
        ]

        hasil = manager.filter_pengeluaran(kategori="Pakan")

        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0]["kategori"], "Pakan")

    # Pengujian filter siklus
    def test_filter_siklus(self):
        manager = ExpenseManager()

        manager.data = [
            {"kategori": "Pakan", "id_siklus": "S001", "total": "150000"},
            {"kategori": "Obat", "id_siklus": "S002", "total": "50000"}
        ]

        hasil = manager.filter_pengeluaran(id_siklus="S001")

        self.assertEqual(len(hasil), 1)

    # Pengujian filter rentang total
    def test_filter_rentang_total(self):
        manager = ExpenseManager()

        manager.data = [
            {"kategori": "Pakan", "id_siklus": "S001", "total": "150000"},
            {"kategori": "Obat", "id_siklus": "S001", "total": "50000"},
            {"kategori": "Benih", "id_siklus": "S001", "total": "250000"}
        ]

        hasil = manager.filter_pengeluaran(
            min_total=50000,
            max_total=200000
        )

        self.assertEqual(len(hasil), 2)

    # Pengujian ubah pengeluaran
    def test_ubah_pengeluaran(self):
        manager = ExpenseManager()

        manager.data = [
            {
                "id": "1",
                "id_siklus": "SKL001",
                "nama": "Pakan Lele",
                "kategori": "Pakan",
                "tanggal": "2026-11-18",
                "jumlah": "10",
                "satuan": "kg",
                "harga_satuan": "15000",
                "total": "150000",
                "keterangan": ""
            }
        ]

        # Mengganti data penyimpanan dengan fungsi sementara
        from unittest.mock import patch

        with patch("services.expense_manager.write_csv", return_value=True):
            hasil = manager.ubah_pengeluaran(
                "1",
                "SKL001",
                "Pakan Lele Premium",
                "Pakan",
                "2026-11-19",
                12,
                "kg",
                20000,
                "Perubahan pembelian"
            )

        self.assertTrue(hasil)
        self.assertEqual(manager.data[0]["nama"], "Pakan Lele Premium")
        self.assertEqual(manager.data[0]["total"], "240000.0")

    def test_ubah_pengeluaran_id_tidak_ditemukan(self):
        manager = ExpenseManager()
        manager.data = []

        with self.assertRaises(ValueError):
            manager.ubah_pengeluaran(
                "999",
                "SKL001",
                "Pakan Lele",
                "Pakan",
                "2026-11-19",
                10,
                "kg",
                15000
            )

    # Pengujian hapus pengeluaran
    def test_hapus_pengeluaran(self):
        manager = ExpenseManager()

        manager.data = [
            {
                "id": "1",
                "id_siklus": "SKL001",
                "nama": "Pakan Lele",
                "kategori": "Pakan",
                "tanggal": "2026-11-18",
                "jumlah": "10",
                "satuan": "kg",
                "harga_satuan": "15000",
                "total": "150000",
                "keterangan": ""
            },
            {
                "id": "2",
                "id_siklus": "SKL001",
                "nama": "Obat Lele",
                "kategori": "Obat",
                "tanggal": "2026-11-19",
                "jumlah": "2",
                "satuan": "botol",
                "harga_satuan": "25000",
                "total": "50000",
                "keterangan": ""
            }
        ]

        from unittest.mock import patch

        with patch("services.expense_manager.write_csv", return_value=True):
            hasil = manager.hapus_pengeluaran("1")

        self.assertTrue(hasil)
        self.assertEqual(len(manager.data), 1)
        self.assertEqual(manager.data[0]["id"], "2")

    def test_hapus_pengeluaran_id_tidak_ditemukan(self):
        manager = ExpenseManager()
        manager.data = []

        with self.assertRaises(ValueError):
            manager.hapus_pengeluaran("999")

    def test_tambah_pengeluaran_menggunakan_id_diatas_maksimum(self):
        manager = ExpenseManager()
        manager.data = [
            {"id": "1"},
            {"id": "3"},
        ]

        from unittest.mock import patch

        with patch("services.expense_manager.write_csv", return_value=True):
            manager.tambah_pengeluaran(
                "SKL001", "Pakan", "Pakan", "2026-11-20", 1, "kg", 1000
            )

        self.assertEqual(manager.data[-1]["id"], "4")

if __name__ == "__main__":
    unittest.main()