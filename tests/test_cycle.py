import unittest

from services.cycle_manager import (
    tampilkan_siklus,
    tambah_siklus,
    selesaikan_siklus,
    ubah_siklus
)

from storage.file_handler import read_csv, write_csv


class TestCycle(unittest.TestCase):

    def setUp(self):
        # Menyimpan data asli sebelum pengujian.
        self.data_kolam = read_csv("ponds.csv")
        self.data_siklus = read_csv("cycles.csv")

        # Menambahkan kolam khusus untuk pengujian.
        kolam_uji = {
            "id_kolam": "KLM_TEST",
            "nama_kolam": "Kolam Pengujian",
            "luas": "12",
            "kapasitas": "1000",
            "keterangan": "Data pengujian"
        }

        self.data_kolam.append(kolam_uji)

        kolom_kolam = [
            "id_kolam", "nama_kolam", "luas",
            "kapasitas", "keterangan"
        ]

        write_csv("ponds.csv", kolom_kolam, self.data_kolam)

    def tearDown(self):
        # Mengembalikan data asli setelah pengujian.
        kolom_kolam = [
            "id_kolam", "nama_kolam", "luas",
            "kapasitas", "keterangan"
        ]

        kolom_siklus = [
            "id_siklus", "id_kolam", "nama_siklus",
            "tanggal_mulai", "tanggal_selesai",
            "status", "keterangan"
        ]

        write_csv("ponds.csv", kolom_kolam, self.data_kolam[:-1])
        write_csv("cycles.csv", kolom_siklus, self.data_siklus)

    def test_tambah_siklus(self):
        hasil = tambah_siklus(
            "KLM_TEST",
            "Siklus Pengujian",
            "2026-12-01",
            "Pengujian siklus"
        )

        self.assertTrue(hasil)

    def test_tampilkan_siklus(self):
        hasil = tampilkan_siklus()

        self.assertIsInstance(hasil, list)

    def test_kolam_tidak_ditemukan(self):
        with self.assertRaises(ValueError):
            tambah_siklus(
                "KLM999",
                "Siklus Baru",
                "2026-12-01"
            )

    def test_nama_siklus_kosong(self):
        with self.assertRaises(ValueError):
            tambah_siklus(
                "KLM_TEST",
                "",
                "2026-12-01"
            )

    def test_kolam_sudah_memiliki_siklus_aktif(self):
        data = [
            {
                "id_siklus": "SKL_TEST",
                "id_kolam": "KLM_TEST",
                "nama_siklus": "Siklus Aktif",
                "tanggal_mulai": "2026-12-01",
                "tanggal_selesai": "",
                "status": "Aktif",
                "keterangan": ""
            }
        ]

        kolom = [
            "id_siklus", "id_kolam", "nama_siklus",
            "tanggal_mulai", "tanggal_selesai",
            "status", "keterangan"
        ]

        write_csv("cycles.csv", kolom, data)

        with self.assertRaises(ValueError):
            tambah_siklus(
                "KLM_TEST",
                "Siklus Kedua",
                "2026-12-02"
            )
def test_selesaikan_siklus(self):
    tambah_siklus(
        "KLM_TEST",
        "Siklus Uji",
        "2026-12-01"
    )

    data = tampilkan_siklus()
    id_siklus = data[-1]["id_siklus"]

    hasil = selesaikan_siklus(id_siklus, "2026-12-30")

    self.assertTrue(hasil)

    data = tampilkan_siklus()

    self.assertEqual(data[-1]["status"], "Selesai")
    self.assertEqual(data[-1]["tanggal_selesai"], "2026-12-30")


def test_selesaikan_siklus_tanpa_tanggal(self):
    with self.assertRaises(ValueError):
        selesaikan_siklus("SKL001", "")


def test_ubah_siklus(self):
    tambah_siklus(
        "KLM_TEST",
        "Siklus Uji",
        "2026-12-01"
    )

    data = tampilkan_siklus()
    id_siklus = data[-1]["id_siklus"]

    hasil = ubah_siklus(
        id_siklus,
        "Siklus Uji Baru",
        "Perubahan keterangan"
    )

    self.assertTrue(hasil)

    data = tampilkan_siklus()

    self.assertEqual(data[-1]["nama_siklus"], "Siklus Uji Baru")
    self.assertEqual(data[-1]["keterangan"], "Perubahan keterangan")


def test_ubah_siklus_tanpa_nama(self):
    with self.assertRaises(ValueError):
        ubah_siklus("SKL001", "")

if __name__ == "__main__":
    unittest.main()
