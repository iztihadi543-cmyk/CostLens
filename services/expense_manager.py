from storage.file_handler import read_csv, write_csv
from utils.validation import validasi_pengeluaran


class ExpenseManager:
    """
    Mengelola penambahan, pembacaan, dan penyimpanan data pengeluaran.
    """

    def __init__(self):
        self.data = read_csv("expenses.csv")

    def tambah_pengeluaran(
        self, id_siklus, nama, kategori, tanggal,
        jumlah, satuan, harga_satuan, keterangan=""
    ):


        """
        Menambahkan satu data pengeluaran baru.
        """

        validasi_pengeluaran(nama, tanggal, jumlah, harga_satuan)

        total = float(jumlah) * float(harga_satuan)

        next_id = 1
        for pengeluaran in self.data:
            try:
                next_id = max(next_id, int(pengeluaran.get("id", "0")) + 1)
            except ValueError:
                continue

        data_baru = {
            "id": str(next_id),
            "id_siklus": id_siklus,
            "nama": nama,
            "kategori": kategori,
            "tanggal": tanggal,
            "jumlah": str(jumlah),
            "satuan": satuan,
            "harga_satuan": str(harga_satuan),
            "total": str(total),
            "keterangan": keterangan
        }

        self.data.append(data_baru)

        kolom = [
            "id", "id_siklus", "nama", "kategori", "tanggal",
            "jumlah", "satuan", "harga_satuan", "total", "keterangan"
        ]

        return write_csv("expenses.csv", kolom, self.data)

    def ubah_pengeluaran(
        self, id_pengeluaran, id_siklus, nama, kategori,
        tanggal, jumlah, satuan, harga_satuan, keterangan=""
    ):
        """
        Mengubah data pengeluaran berdasarkan ID.
        """

        validasi_pengeluaran(nama, tanggal, jumlah, harga_satuan)

        pengeluaran_ditemukan = False

        for pengeluaran in self.data:
            if pengeluaran["id"] == id_pengeluaran:

                total = float(jumlah) * float(harga_satuan)

                pengeluaran["id_siklus"] = id_siklus
                pengeluaran["nama"] = nama
                pengeluaran["kategori"] = kategori
                pengeluaran["tanggal"] = tanggal
                pengeluaran["jumlah"] = str(jumlah)
                pengeluaran["satuan"] = satuan
                pengeluaran["harga_satuan"] = str(harga_satuan)
                pengeluaran["total"] = str(total)
                pengeluaran["keterangan"] = keterangan

                pengeluaran_ditemukan = True
                break

        if not pengeluaran_ditemukan:
            raise ValueError("Data pengeluaran tidak ditemukan.")

        kolom = [
            "id", "id_siklus", "nama", "kategori", "tanggal",
            "jumlah", "satuan", "harga_satuan", "total", "keterangan"
        ]

        return write_csv("expenses.csv", kolom, self.data)

    def hapus_pengeluaran(self, id_pengeluaran):
        """
        Menghapus data pengeluaran berdasarkan ID.
        """

        data_baru = []
        pengeluaran_ditemukan = False

        for pengeluaran in self.data:
            if pengeluaran["id"] == id_pengeluaran:
                pengeluaran_ditemukan = True
            else:
                data_baru.append(pengeluaran)

        if not pengeluaran_ditemukan:
            raise ValueError("Data pengeluaran tidak ditemukan.")

        self.data = data_baru

        kolom = [
            "id", "id_siklus", "nama", "kategori", "tanggal",
            "jumlah", "satuan", "harga_satuan", "total", "keterangan"
        ]

        return write_csv("expenses.csv", kolom, self.data)

    def hitung_total(self, *jumlah_pengeluaran):
        """
        Menghitung total dari beberapa nilai pengeluaran.
        """

        total = 0

        for jumlah in jumlah_pengeluaran:
            total += float(jumlah)

        return total

    def hitung_total_siklus(self, id_siklus):
        """
        Menghitung seluruh pengeluaran berdasarkan ID siklus.
        """

        total = 0

        for pengeluaran in self.data:
            if pengeluaran["id_siklus"] == id_siklus:
                total += float(pengeluaran["total"])

        return total

    def tampilkan_pengeluaran(self):
        """
        Mengembalikan seluruh data pengeluaran.
        """

        return self.data

    def cari_pengeluaran(self, keyword):
        """
        Mencari pengeluaran berdasarkan ID, nama, atau kategori
        menggunakan algoritma Linear Search.
        """

        hasil = []

        keyword = keyword.lower()

        for pengeluaran in self.data:
            if (keyword in pengeluaran["id"].lower()
                or keyword in pengeluaran["nama"].lower()
                or keyword in pengeluaran["kategori"].lower()):

                hasil.append(pengeluaran)

        return hasil

    def urutkan_pengeluaran(self, berdasarkan, urutan="asc"):
        """
        Mengurutkan data menggunakan Bubble Sort dan lambda.
        """

        data = self.data.copy()

        if berdasarkan == "total":
            kunci = lambda item: float(item[berdasarkan])
        else:
            kunci = lambda item: item[berdasarkan].lower()

        for i in range(len(data)):
            for j in range(0, len(data) - i - 1):

                nilai_1 = kunci(data[j])
                nilai_2 = kunci(data[j + 1])

                if urutan == "asc":
                    kondisi = nilai_1 > nilai_2
                else:
                    kondisi = nilai_1 < nilai_2

                if kondisi:
                    data[j], data[j + 1] = data[j + 1], data[j]

        return data

    def filter_pengeluaran(self, **filters):
        """
        Menyaring data pengeluaran berdasarkan beberapa kriteria.
        """

        hasil = []

        for pengeluaran in self.data:
            cocok = True

            if "kategori" in filters:
                if pengeluaran["kategori"].lower() != filters["kategori"].lower():
                    cocok = False

            if "id_siklus" in filters:
                if pengeluaran["id_siklus"] != filters["id_siklus"]:
                    cocok = False

            if "min_total" in filters:
                if float(pengeluaran["total"]) < float(filters["min_total"]):
                    cocok = False

            if "max_total" in filters:
                if float(pengeluaran["total"]) > float(filters["max_total"]):
                    cocok = False

            if cocok:
                hasil.append(pengeluaran)

        return hasil

