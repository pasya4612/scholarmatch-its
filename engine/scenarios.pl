:- encoding(utf8).
/*  Skenario inferensi (dari proposal, S1–S4) + S5 untuk hierarki & atribut turunan.
    tanggal_evaluasi dibekukan agar hasil dapat direproduksi.
*/
skenario(s1, 'Layak untuk sebagian beasiswa',
    [tanggal_evaluasi=date(2026,12,7), semester=4, ipk=3.40,
     departemen=teknik_informatika, aktif_organisasi=true, beasiswa_aktif=[]]).
skenario(s2, 'Syarat departemen',
    [tanggal_evaluasi=date(2026,12,7), semester=5, ipk=3.30,
     departemen=teknik_informatika, beasiswa_aktif=[]]).
skenario(s3_proposal, 'Data belum tersedia (persis seperti proposal)',
    [tanggal_evaluasi=date(2026,12,7), semester=4]).
skenario(s3, 'Data belum tersedia (hanya IPK yang kosong)',
    [tanggal_evaluasi=date(2026,12,7), semester=4, aktif_organisasi=true, beasiswa_aktif=[]]).
skenario(s4, 'Konflik antarbeasiswa',
    [tanggal_evaluasi=date(2026,12,7), semester=4, ipk=3.20,
     aktif_organisasi=true, beasiswa_aktif=[kip_kuliah]]).
skenario(s5, 'Hierarki wilayah/departemen dan usia turunan',
    [tanggal_evaluasi=date(2026,12,7), semester=3, ipk=3.30,
     departemen=teknik_elektro, domisili=kab_kutai_timur,
     tanggal_lahir=date(2005,3,10), wni=true, status_menikah=belum,
     status_bekerja=false, aktif_organisasi=true, sertifikat_akademik=true,
     beasiswa_aktif=[]]).

profil(S, P) :- skenario(S, _, P).
