
import sqlite3

from database.db_connector import (
    init_db,
    get_connection
)


def check_database():

    print("=" * 50)
    print("PEMERIKSAAN DATABASE CASSAVACARE")
    print("=" * 50)

    # Memastikan database dan tabel sudah tersedia
    init_db()

    connection = get_connection()

    try:
        # ==================================
        # 1. MEMERIKSA KATEGORI PENYAKIT
        # ==================================

        diseases = connection.execute(
            """
            SELECT id, class_index, code, name
            FROM diseases
            ORDER BY class_index
            """
        ).fetchall()

        print("\n1. DATA KATEGORI PENYAKIT")

        print("Jumlah kategori:", len(diseases))

        for disease in diseases:
            print(
                f"ID: {disease['id']} | "
                f"Label: {disease['class_index']} | "
                f"Nama: {disease['name']}"
            )

        # ==================================
        # 2. MEMERIKSA RIWAYAT UPLOAD
        # ==================================

        history = connection.execute(
            """
            SELECT
                id,
                original_filename,
                stored_filename,
                status,
                confidence,
                created_at
            FROM detection_history
            ORDER BY id DESC
            """
        ).fetchall()

        print("\n2. RIWAYAT DETEKSI")

        print("Jumlah riwayat:", len(history))

        for item in history:
            print(
                f"ID: {item['id']} | "
                f"File: {item['original_filename']} | "
                f"Status: {item['status']} | "
                f"Confidence: {item['confidence']}"
            )

        print("\n" + "=" * 50)
        print("PEMERIKSAAN DATABASE SELESAI")
        print("=" * 50)

    except sqlite3.Error as error:
        print("Terjadi kesalahan database:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    check_database()
