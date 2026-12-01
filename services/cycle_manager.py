from storage.file_handler import read_csv, write_csv


def tampilkan_siklus():
    """
    Mengambil seluruh data siklus budidaya.
    """

    return read_csv("cycles.csv")


def tambah_siklus(
    id_kolam, nama_siklus, tanggal_mulai, keterangan=""
):
    """
    Menambahkan siklus budidaya baru.
    """

    if id_kolam == "":
        raise ValueError("Kolam harus dipilih.")

    if nama_siklus == "":
        raise ValueError("Nama siklus tidak boleh kosong.")

    if tanggal_mulai == "":
        raise ValueError("Tanggal mulai harus diisi.")

    data_kolam = read_csv("ponds.csv")
    data_siklus = read_csv("cycles.csv")

    kolam_ditemukan = False

    for kolam in data_kolam:
        if kolam["id_kolam"] == id_kolam:
            kolam_ditemukan = True

    if not kolam_ditemukan:
        raise ValueError("Kolam tidak ditemukan.")

    for siklus in data_siklus:
        if siklus["id_kolam"] == id_kolam and siklus["status"] == "Aktif":
            raise ValueError("Kolam masih memiliki siklus aktif.")

    nomor_id = 1
    for siklus in data_siklus:
        try:
            nomor_id = max(
                nomor_id, int(siklus["id_siklus"].replace("SKL", "")) + 1
            )
        except (KeyError, ValueError):
            continue

    data_baru = {
        "id_siklus": "SKL" + str(nomor_id).zfill(3),
        "id_kolam": id_kolam,
        "nama_siklus": nama_siklus,
        "tanggal_mulai": tanggal_mulai,
        "tanggal_selesai": "",
        "status": "Aktif",
        "keterangan": keterangan
    }

    data_siklus.append(data_baru)

    kolom = [
        "id_siklus",
        "id_kolam",
        "nama_siklus",
        "tanggal_mulai",
        "tanggal_selesai",
        "status",
        "keterangan"
    ]

    return write_csv("cycles.csv", kolom, data_siklus)

def selesaikan_siklus(id_siklus, tanggal_selesai):
    """
    Mengubah status siklus menjadi Selesai dan menyimpan tanggal selesai.
    """

    if tanggal_selesai == "":
        raise ValueError("Tanggal selesai harus diisi.")

    data = read_csv("cycles.csv")
    siklus_ditemukan = False

    for siklus in data:
        if siklus["id_siklus"] == id_siklus:
            if siklus["status"] != "Aktif":
                raise ValueError("Siklus sudah selesai.")

            siklus["status"] = "Selesai"
            siklus["tanggal_selesai"] = tanggal_selesai
            siklus_ditemukan = True
            break

    if not siklus_ditemukan:
        raise ValueError("Siklus tidak ditemukan.")

    kolom = [
        "id_siklus",
        "id_kolam",
        "nama_siklus",
        "tanggal_mulai",
        "tanggal_selesai",
        "status",
        "keterangan"
    ]

    return write_csv("cycles.csv", kolom, data)

def ubah_siklus(id_siklus, nama_siklus, keterangan=""):
    """
    Mengubah nama dan keterangan siklus budidaya.
    """

    if nama_siklus == "":
        raise ValueError("Nama siklus tidak boleh kosong.")

    data = read_csv("cycles.csv")
    siklus_ditemukan = False

    for siklus in data:
        if siklus["id_siklus"] == id_siklus:
            siklus["nama_siklus"] = nama_siklus
            siklus["keterangan"] = keterangan
            siklus_ditemukan = True
            break

    if not siklus_ditemukan:
        raise ValueError("Siklus tidak ditemukan.")

    kolom = [
        "id_siklus",
        "id_kolam",
        "nama_siklus",
        "tanggal_mulai",
        "tanggal_selesai",
        "status",
        "keterangan"
    ]

    return write_csv("cycles.csv", kolom, data)


def hapus_siklus(id_siklus):
    """
    Menghapus siklus yang belum memiliki catatan pengeluaran.
    """

    data_siklus = read_csv("cycles.csv")
    data_pengeluaran = read_csv("expenses.csv")

    for pengeluaran in data_pengeluaran:
        if pengeluaran.get("id_siklus") == id_siklus:
            raise ValueError(
                "Siklus tidak dapat dihapus karena memiliki pengeluaran."
            )

    data_baru = [
        siklus for siklus in data_siklus
        if siklus["id_siklus"] != id_siklus
    ]

    if len(data_baru) == len(data_siklus):
        return False

    kolom = [
        "id_siklus",
        "id_kolam",
        "nama_siklus",
        "tanggal_mulai",
        "tanggal_selesai",
        "status",
        "keterangan"
    ]

    return write_csv("cycles.csv", kolom, data_baru)