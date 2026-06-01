from urllib import request
from django.shortcuts import render, redirect, get_object_or_404
from django.db import connection
from django.http import HttpResponse
from django.utils.html import escape

def dictfetchall(cursor):
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def dictfetchone(cursor):
    """Mengubah satu hasil query menjadi dictionary."""
    columns = [col[0] for col in cursor.description]
    row = cursor.fetchone()

    if row is None:
        return None

    return dict(zip(columns, row))



def siswa_list(request):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT id, nama, umur, tgl_lahir, status_hadir, nilai_akhir
            FROM siswa
            ORDER BY id DESC
        """)
        data_siswa = dictfetchall(cursor)

    rows = ""
    for siswa in data_siswa:
        rows += f"""
        <tr>
            <td>{escape(siswa['id'])}</td>
            <td>{escape(siswa['nama'])}</td>
            <td>{escape(siswa['umur'])}</td>
            <td>{escape(siswa['tgl_lahir'])}</td>
            <td>{escape(siswa['status_hadir'])}</td>
            <td>{escape(siswa['nilai_akhir'])}</td>
        </tr>
        """



    # return HttpResponse(html)
    return render(request, 'list.html', {
        'keyword': 'apa NIP ustadz febri?',
        'data_siswa': data_siswa})




def siswa_detail(request, id):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT * FROM siswa
            WHERE id = %s
            """,
            [id]
        )
        siswa = dictfetchone(cursor)    

    return render(request, 'detail.html', {
        'siswa': siswa,
    })



def siswa_create(request):
    if request.method == 'POST':
        # Ambil data dari form inputan
        nama = request.POST.get('nama')
        umur = request.POST.get('umur')
        tgl_lahir = request.POST.get('tgl_lahir')
        nilai_akhir = request.POST.get('nilai_akhir')
        
        # Karena checkbox kalau tidak dicentang nilainya None, kita validasi jadi True/False
        status_hadir = True if request.POST.get('status_hadir') == 'true' else False

        # Query SQL untuk insert data baru ke database PostgreSQL
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO siswa (nama, umur, tgl_lahir, status_hadir, nilai_akhir)
                VALUES (%s, %s, %s, %s, %s)
            """, [nama, umur, tgl_lahir, status_hadir, nilai_akhir])
            
        # Setelah sukses menyimpan, lempar halaman kembali ke daftar siswa
        return redirect('siswa_list')

    # Jika method-nya GET, tampilkan form kosongnya
    return render(request, 'form.html')

def siswa_update(request, id):
    if request.method == 'POST':
        # Ambil data dari form inputan
        nama = request.POST.get('nama')
        umur = request.POST.get('umur')
        tgl_lahir = request.POST.get('tgl_lahir')
        nilai_akhir = request.POST.get('nilai_akhir')
        
        # Karena checkbox kalau tidak dicentang nilainya None, kita validasi jadi True/False
        status_hadir = True if request.POST.get('status_hadir') == 'true' else False

        # Query SQL untuk update data ke database PostgreSQL
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE siswa
                SET nama = %s, umur = %s, tgl_lahir = %s, status_hadir = %s, nilai_akhir = %s
                WHERE id = %s
            """, [nama, umur, tgl_lahir, status_hadir, nilai_akhir, id])
            
        # Setelah sukses menyimpan, lempar halaman kembali ke daftar siswa
        return redirect('siswa_list')

    # Jika method-nya GET, tampilkan form dengan data yang sudah ada
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT * FROM siswa
            WHERE id = %s
            """,
            [id]
        )
        siswa = dictfetchone(cursor)    

    return render(request, 'update.html', {
        'siswa': siswa,
    })



def siswa_delete(request, id):
    # 1. Ambil data siswa dulu dari database buat ditampilkan di card konfirmasi
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT id, nama, umur, tgl_lahir 
            FROM siswa 
            WHERE id = %s
        """, [id])
        siswa_data = dictfetchall(cursor)

    # Jika ID siswa tidak ditemukan di database
    if not siswa_data:
        return HttpResponse("Siswa tidak ditemukan", status=404)
        
    siswa = siswa_data[0]

    # 2. Jika user menekan tombol "Ya, Hapus" (Method POST)
    if request.method == 'POST':
        with connection.cursor() as cursor:
            cursor.execute("""
                DELETE FROM siswa 
                WHERE id = %s
            """, [id])
        
        # Setelah berhasil dihapus, redirect balik ke halaman daftar siswa
        return redirect('siswa_list')

    # 3. Jika user baru membuka halaman (Method GET), tampilkan template konfirmasi
    return render(request, 'delete.html', {'siswa': siswa})