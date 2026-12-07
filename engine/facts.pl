:- encoding(utf8).
% facts.pl — DIBANGKITKAN OTOMATIS dari data/*.csv. Jangan disunting manual.
% Ubah data di sumber (CSV/Neo4j), lalu jalankan: python -m kb.export_facts
:- discontiguous syarat/6, teks_syarat/2, sumber_syarat/3, dokumen/4.
:- dynamic beasiswa/6, syarat/6, dokumen/4, eksklusif_dengan/3.

periode_aktif(2026).

% penyedia(Id, Nama, Jenis).
penyedia(djarum_foundation,'Djarum Foundation',swasta_industri).
penyedia(bank_indonesia,'Bank Indonesia',lembaga).
penyedia(bca,'PT Bank Central Asia Tbk',swasta_industri).
penyedia(zte,'PT ZTE Indonesia',swasta_industri).
penyedia(baznas,'BAZNAS RI',lembaga).
penyedia(abb_jdf,'ABB Jürgen Dormann Foundation',yayasan).
penyedia(synergy,'PT Synergy Engineering',swasta_industri).
penyedia(pemprov_dki,'Pemerintah Provinsi DKI Jakarta',pemerintah_daerah).
penyedia(pemkot_surabaya,'Pemerintah Kota Surabaya',pemerintah_daerah).
penyedia(pemprov_kaltim,'Pemerintah Provinsi Kalimantan Timur',pemerintah_daerah).
penyedia(pemkab_kutim,'Pemerintah Kabupaten Kutai Timur',pemerintah_daerah).
penyedia(erlangga,'Erlangga',swasta_industri).
penyedia(brin,'Badan Riset dan Inovasi Nasional',pemerintah_pusat).
penyedia(kemdiktisaintek,'Kemendiktisaintek',pemerintah_pusat).
penyedia(ikoma_its,'IKOMA / LPDA ITS',internal_its).

% beasiswa(Id, Nama, Penyedia, SumberDana, IkatanDinas, Periode).
beasiswa(djarum_plus,'Djarum Beasiswa Plus',djarum_foundation,swasta,false,2026).
beasiswa(bi_reguler,'Beasiswa Bank Indonesia Reguler',bank_indonesia,bank_indonesia,false,2026).
beasiswa(bi_unggulan,'Beasiswa Bank Indonesia Unggulan',bank_indonesia,bank_indonesia,false,2026).
beasiswa(bakti_bca,'Beasiswa Bakti BCA',bca,swasta,false,2026).
beasiswa(zte,'Beasiswa ZTE Indonesia',zte,swasta,false,2026).
beasiswa(cendekia_baznas,'Beasiswa Cendekia BAZNAS',baznas,zakat,false,2026).
beasiswa(jurgen_dormann,'Beasiswa Jürgen Dormann',abb_jdf,yayasan,false,2026).
beasiswa(synergy,'Beasiswa Synergy Engineering',synergy,swasta,true,2026).
beasiswa(kjmu,'Kartu Jakarta Mahasiswa Unggul (KJMU)',pemprov_dki,apbd,false,2026).
beasiswa(pemuda_tangguh,'Beasiswa Pemuda Tangguh Surabaya',pemkot_surabaya,apbd,false,2026).
beasiswa(tuntas_kaltim,'Beasiswa Kaltim Tuntas',pemprov_kaltim,apbd,false,2026).
beasiswa(tuntas_kutim,'Beasiswa Tuntas Kutai Timur',pemkab_kutim,apbd,false,2026).
beasiswa(bakti_erlangga,'Beasiswa Bakti Erlangga',erlangga,swasta,false,2026).
beasiswa(brin_talenta,'BRIN Talenta Riset dan Inovasi',brin,apbn,false,2026).
beasiswa(kip_kuliah,'KIP Kuliah',kemdiktisaintek,apbn,false,2026).
beasiswa(kipk_living_cost,'KIP-K Skema 2 Living Cost (IKOMA/LPDA ITS)',ikoma_its,internal,false,2026).
beasiswa(ikoma_ukt,'Bantuan UKT IKOMA ITS',ikoma_its,internal,false,2026).

% sumber(Id, Judul, Penerbit, Url, TanggalAkses, Jenis).
sumber('S01','Buku Saku Beasiswa ITS','Direktorat Kemahasiswaan ITS','https://www.its.ac.id/telektro/wp-content/uploads/sites/27/2026/11/Buku-Saku-Beasiswa-ITS.pdf',date(2026,12,7),resmi_its).
sumber('S02','Djarum Beasiswa Plus 2026/2027 Resmi Dibuka','Kompas TV (9 April 2026)','https://www.kompas.tv/pendidikan/661858/djarum-beasiswa-plus-2026-2027-resmi-dibuka-cek-syarat-dan-jadwal-pendaftarannya',date(2026,12,7),berita).

% atribut(Id, Label, Tipe, Kategori, Pertanyaan).
atribut(ipk,'IPK',angka,akademik,'IPK terakhir (skala 4)').
atribut(ips,'IPS semester terakhir',angka,akademik,'IPS semester terakhir').
atribut(semester,'Semester',bulat,akademik,'Semester yang sedang ditempuh').
atribut(sks,'SKS lulus',bulat,akademik,'Total SKS yang sudah lulus').
atribut(nilai_terendah,'Nilai huruf terendah','ordinal:nilai_huruf',akademik,'Nilai huruf terendah di transkrip').
atribut(skem,'Skor SKEM',angka,akademik,'Skor SKEM').
atribut(toefl_itp,'TOEFL ITP',bulat,akademik,'Skor TOEFL ITP').
atribut(toefl_ibt,'TOEFL iBT',bulat,akademik,'Skor TOEFL iBT').
atribut(toefl_cbt,'TOEFL CBT',bulat,akademik,'Skor TOEFL CBT').
atribut(ielts,'IELTS',angka,akademik,'Skor IELTS').
atribut(sertifikat_akademik,'Sertifikat prestasi akademik',boolean,akademik,'Punya sertifikat prestasi akademik?').
atribut(prestasi_non_akademik,'Prestasi non-akademik tertinggi','ordinal:tingkat_prestasi',akademik,'Tingkat prestasi non-akademik tertinggi').
atribut(departemen,'Departemen/prodi',unit_akademik,administratif,'Departemen atau prodi').
atribut(domisili,'Domisili (kab/kota KTP)',wilayah,administratif,'Kabupaten/kota domisili sesuai KTP').
atribut(tanggal_lahir,'Tanggal lahir',tanggal,administratif,'Tanggal lahir').
atribut(wni,'Warga negara Indonesia',boolean,administratif,'Warga negara Indonesia?').
atribut(status_menikah,'Status pernikahan','pilihan:belum|menikah',administratif,'Status pernikahan').
atribut(aktif_organisasi,'Aktif organisasi',boolean,administratif,'Aktif di organisasi (dalam/luar kampus)?').
atribut(beasiswa_aktif,'Beasiswa yang sedang diterima',daftar_beasiswa,administratif,'Beasiswa yang sedang diterima').
atribut(skema_kipk,'Skema KIP-K',bulat,administratif,'Skema KIP-K yang diterima').
atribut(status_bekerja,'Bekerja/terikat dinas',boolean,administratif,'Sedang bekerja penuh waktu atau terikat ikatan dinas?').
atribut(tahun_lulus_sma,'Tahun lulus SMA',bulat,administratif,'Tahun lulus SMA/sederajat').
atribut(penghasilan_ortu,'Penghasilan orang tua (Rp/bulan)',angka,ekonomi,'Penghasilan gabungan orang tua per bulan (Rp)').
atribut(terdaftar_dtks,'Terdaftar DTKS/DTSEN',boolean,ekonomi,'Keluarga terdaftar di DTKS/DTSEN?').
atribut(memiliki_sktm,'Memiliki SKTM',boolean,ekonomi,'Punya surat keterangan tidak mampu (SKTM)?').
atribut(pemegang_kip_kks,'Pemegang KIP/KKS',boolean,ekonomi,'Pemegang KIP atau Kartu Keluarga Sejahtera?').
atribut(tidak_mampu_bayar_ukt,'Tidak mampu bayar UKT',boolean,ekonomi,'Saat ini tidak mampu membayar UKT?').
atribut(jenjang,'Jenjang',lingkup,administratif,'(lingkup sistem: S1)').
atribut(jenis_pt,'Jenis perguruan tinggi',lingkup,administratif,'(lingkup sistem: PTN)').
atribut(usia,'Usia',turunan,administratif,'(diturunkan dari tanggal lahir)').

% entitas(Id, Label, Jenis).  bagian_dari(Anak, Induk).
entitas(indonesia,'Indonesia',negara).
entitas(jawa_timur,'Provinsi Jawa Timur',provinsi).
entitas(kota_surabaya,'Kota Surabaya',kota).
entitas(kab_sidoarjo,'Kabupaten Sidoarjo',kabupaten).
entitas(kab_jember,'Kabupaten Jember',kabupaten).
entitas(dki_jakarta,'Provinsi DKI Jakarta',provinsi).
entitas(kota_jakarta_selatan,'Kota Administrasi Jakarta Selatan',kota).
entitas(kota_jakarta_timur,'Kota Administrasi Jakarta Timur',kota).
entitas(kalimantan_timur,'Provinsi Kalimantan Timur',provinsi).
entitas(kab_kutai_timur,'Kabupaten Kutai Timur',kabupaten).
entitas(kota_balikpapan,'Kota Balikpapan',kota).
entitas(kota_samarinda,'Kota Samarinda',kota).
entitas(its,'Institut Teknologi Sepuluh Nopember',institusi).
entitas(fteic,'Fakultas Teknologi Elektro dan Informatika Cerdas',fakultas).
entitas(ftirs,'Fakultas Teknologi Industri dan Rekayasa Sistem',fakultas).
entitas(fsad,'Fakultas Sains dan Analitika Data',fakultas).
entitas(fv,'Fakultas Vokasi',fakultas).
entitas(teknik_informatika,'Teknik Informatika',departemen).
entitas(sistem_informasi,'Sistem Informasi',departemen).
entitas(teknik_elektro,'Teknik Elektro',departemen).
entitas(teknik_telekomunikasi,'Teknik Telekomunikasi',prodi).
entitas(teknik_komputer,'Teknik Komputer',departemen).
entitas(teknik_mesin,'Teknik Mesin',departemen).
entitas(teknik_fisika,'Teknik Fisika',departemen).
entitas(teknik_kimia,'Teknik Kimia',departemen).
entitas(fisika,'Fisika',departemen).
entitas(teknik_instrumentasi,'Teknik Instrumentasi',departemen).
entitas(teknik_kimia_industri,'Teknik Kimia Industri',departemen).
entitas(teknik_elektro_otomasi,'Teknik Elektro Otomasi',departemen).
bagian_dari(jawa_timur,indonesia).
bagian_dari(kota_surabaya,jawa_timur).
bagian_dari(kab_sidoarjo,jawa_timur).
bagian_dari(kab_jember,jawa_timur).
bagian_dari(dki_jakarta,indonesia).
bagian_dari(kota_jakarta_selatan,dki_jakarta).
bagian_dari(kota_jakarta_timur,dki_jakarta).
bagian_dari(kalimantan_timur,indonesia).
bagian_dari(kab_kutai_timur,kalimantan_timur).
bagian_dari(kota_balikpapan,kalimantan_timur).
bagian_dari(kota_samarinda,kalimantan_timur).
bagian_dari(fteic,its).
bagian_dari(ftirs,its).
bagian_dari(fsad,its).
bagian_dari(fv,its).
bagian_dari(teknik_informatika,fteic).
bagian_dari(sistem_informasi,fteic).
bagian_dari(teknik_elektro,fteic).
bagian_dari(teknik_telekomunikasi,teknik_elektro).
bagian_dari(teknik_komputer,fteic).
bagian_dari(teknik_mesin,ftirs).
bagian_dari(teknik_fisika,ftirs).
bagian_dari(teknik_kimia,ftirs).
bagian_dari(fisika,fsad).
bagian_dari(teknik_instrumentasi,fv).
bagian_dari(teknik_kimia_industri,fv).
bagian_dari(teknik_elektro_otomasi,fv).

% skala(Skala, Nilai, Peringkat).
skala(nilai_huruf,e,0).
skala(nilai_huruf,d,1).
skala(nilai_huruf,c,2).
skala(nilai_huruf,bc,3).
skala(nilai_huruf,b,4).
skala(nilai_huruf,ab,5).
skala(nilai_huruf,a,6).
skala(tingkat_prestasi,kampus,1).
skala(tingkat_prestasi,kota,2).
skala(tingkat_prestasi,provinsi,3).
skala(tingkat_prestasi,nasional,4).
skala(tingkat_prestasi,internasional,5).

% eksklusif_dengan(A, B, Alasan).  sumber_eksklusif(A, B, Sumber, Lokasi).
eksklusif_dengan(pemuda_tangguh,kip_kuliah,'Pendaftar menyatakan tidak menerima beasiswa sejenis termasuk KIP dan PIP').
sumber_eksklusif(pemuda_tangguh,kip_kuliah,'S01','entri Pemuda Tangguh').

% syarat(Id, Beasiswa, Periode, Jenis, Kategori, Kondisi).
% Kondisi: c(Id,Atribut,Operator,Nilai) | salah_satu([cabang(Label, semua([c(...),...])),...])
syarat('BCA-01',bakti_bca,2026,wajib,administratif,c('BCA-01',wni,eq,true)).
teks_syarat('BCA-01','Warga negara Indonesia').
sumber_syarat('BCA-01','S01','entri Bakti BCA').
syarat('BCA-02',bakti_bca,2026,wajib,administratif,c('BCA-02',status_menikah,eq,belum)).
teks_syarat('BCA-02','Belum menikah').
sumber_syarat('BCA-02','S01','entri Bakti BCA').
syarat('BCA-03',bakti_bca,2026,wajib,administratif,c('BCA-03',usia_pada(date(2025,12,31)),le,21)).
teks_syarat('BCA-03','Masih berusia 21 tahun per 31 Desember 2025').
sumber_syarat('BCA-03','S01','entri Bakti BCA').
syarat('BCA-04',bakti_bca,2026,wajib,administratif,c('BCA-04',jenjang,eq,s1)).
teks_syarat('BCA-04','Mahasiswa S1 non-vokasi').
sumber_syarat('BCA-04','S01','entri Bakti BCA').
syarat('BCA-05',bakti_bca,2026,wajib,administratif,c('BCA-05',jenis_pt,eq,ptn)).
teks_syarat('BCA-05','Kuliah di perguruan tinggi negeri').
sumber_syarat('BCA-05','S01','entri Bakti BCA').
syarat('BCA-06',bakti_bca,2026,wajib,akademik,c('BCA-06',semester,eq,3)).
teks_syarat('BCA-06','Sedang menempuh semester 3').
sumber_syarat('BCA-06','S01','entri Bakti BCA').
syarat('BCA-07',bakti_bca,2026,wajib,administratif,c('BCA-07',beasiswa_aktif,kosong,[])).
teks_syarat('BCA-07','Tidak sedang menerima beasiswa lain').
sumber_syarat('BCA-07','S01','entri Bakti BCA').
syarat('BCA-08',bakti_bca,2026,wajib,administratif,c('BCA-08',status_bekerja,eq,false)).
teks_syarat('BCA-08','Tidak bekerja penuh waktu dan tidak terikat ikatan dinas').
sumber_syarat('BCA-08','S01','entri Bakti BCA').
teks_syarat('BCA-09','Kategori Bantuan Finansial: IPK minimal 3,00').
sumber_syarat('BCA-09','S01','entri Bakti BCA').
teks_syarat('BCA-10','Kategori Bantuan Finansial: SKTM atau rekomendasi kampus').
sumber_syarat('BCA-10','S01','entri Bakti BCA').
teks_syarat('BCA-11','Kategori Prestasi Akademis: IPK minimal 3,25').
sumber_syarat('BCA-11','S01','entri Bakti BCA').
teks_syarat('BCA-12','Kategori Prestasi Akademis: sertifikat prestasi akademik').
sumber_syarat('BCA-12','S01','entri Bakti BCA').
teks_syarat('BCA-13','Kategori Prestasi Non Akademis: prestasi minimal tingkat provinsi').
sumber_syarat('BCA-13','S01','entri Bakti BCA').
dokumen('BCA-D1',bakti_bca,2026,'Komitmen penuh program pengembangan satu tahun; video 30 detik untuk kategori non-akademis').
teks_syarat('BCA-D1','Komitmen penuh program pengembangan satu tahun; video 30 detik untuk kategori non-akademis').
sumber_syarat('BCA-D1','S01','entri Bakti BCA').
syarat('ERL-01',bakti_erlangga,2026,wajib,akademik,c('ERL-01',semester,antara,[3,10])).
teks_syarat('ERL-01','Mahasiswa aktif ITS semester 3 sampai 10').
sumber_syarat('ERL-01','S01','entri Bakti Erlangga').
syarat('ERL-02',bakti_erlangga,2026,wajib,akademik,c('ERL-02',ipk,ge,3.0)).
teks_syarat('ERL-02','IPK minimal 3,00').
sumber_syarat('ERL-02','S01','entri Bakti Erlangga').
syarat('ERL-03',bakti_erlangga,2026,wajib,ekonomi,c('ERL-03',penghasilan_ortu,le,4500000)).
teks_syarat('ERL-03','Penghasilan gabungan orang tua maksimal Rp4.500.000 per bulan').
sumber_syarat('ERL-03','S01','entri Bakti Erlangga').
syarat('ERL-04',bakti_erlangga,2026,wajib,administratif,c('ERL-04',status_bekerja,eq,false)).
teks_syarat('ERL-04','Tidak bekerja dan tidak terikat ikatan dinas').
sumber_syarat('ERL-04','S01','entri Bakti Erlangga').
syarat('ERL-05',bakti_erlangga,2026,wajib,administratif,c('ERL-05',beasiswa_aktif,kosong,[])).
teks_syarat('ERL-05','Tidak sedang menerima beasiswa lain').
sumber_syarat('ERL-05','S01','entri Bakti Erlangga').
syarat('BIR-01',bi_reguler,2026,wajib,administratif,c('BIR-01',jenjang,eq,s1)).
teks_syarat('BIR-01','Mahasiswa aktif S1 ITS').
sumber_syarat('BIR-01','S01','entri Bank Indonesia Reguler').
syarat('BIR-02',bi_reguler,2026,prioritas,akademik,c('BIR-02',semester,eq,4)).
teks_syarat('BIR-02','Diutamakan mahasiswa semester 4').
sumber_syarat('BIR-02','S01','entri Bank Indonesia Reguler').
syarat('BIR-03',bi_reguler,2026,wajib,akademik,c('BIR-03',sks,gt,40)).
teks_syarat('BIR-03','Telah menyelesaikan lebih dari 40 SKS').
sumber_syarat('BIR-03','S01','entri Bank Indonesia Reguler').
syarat('BIR-04',bi_reguler,2026,wajib,akademik,c('BIR-04',ipk,ge,3.0)).
teks_syarat('BIR-04','IPK minimal 3,00').
sumber_syarat('BIR-04','S01','entri Bank Indonesia Reguler').
syarat('BIR-05',bi_reguler,2026,wajib,administratif,c('BIR-05',usia,le,23)).
teks_syarat('BIR-05','Usia maksimal 23 tahun').
sumber_syarat('BIR-05','S01','entri Bank Indonesia Reguler').
syarat('BIR-06',bi_reguler,2026,prioritas,ekonomi,c('BIR-06',memiliki_sktm,eq,true)).
teks_syarat('BIR-06','Diutamakan berasal dari keluarga prasejahtera (SKTM)').
sumber_syarat('BIR-06','S01','entri Bank Indonesia Reguler').
syarat('BIR-07',bi_reguler,2026,wajib,administratif,c('BIR-07',beasiswa_aktif,kosong,[])).
teks_syarat('BIR-07','Tidak sedang menerima beasiswa lain').
sumber_syarat('BIR-07','S01','entri Bank Indonesia Reguler').
dokumen('BIR-D1',bi_reguler,2026,'Bersedia aktif di GenBI; motivation letter dan resume; surat rekomendasi satu tokoh').
teks_syarat('BIR-D1','Bersedia aktif di GenBI; motivation letter dan resume; surat rekomendasi satu tokoh').
sumber_syarat('BIR-D1','S01','entri Bank Indonesia Reguler').
syarat('BIU-01',bi_unggulan,2026,wajib,administratif,c('BIU-01',jenjang,eq,s1)).
teks_syarat('BIU-01','Mahasiswa aktif S1 ITS').
sumber_syarat('BIU-01','S01','entri Bank Indonesia Unggulan').
syarat('BIU-02',bi_unggulan,2026,prioritas,akademik,c('BIU-02',semester,eq,4)).
teks_syarat('BIU-02','Diutamakan mahasiswa semester 4').
sumber_syarat('BIU-02','S01','entri Bank Indonesia Unggulan').
syarat('BIU-03',bi_unggulan,2026,wajib,akademik,c('BIU-03',ipk,ge,3.5)).
teks_syarat('BIU-03','IPK minimal 3,50').
sumber_syarat('BIU-03','S01','entri Bank Indonesia Unggulan').
syarat('BIU-04',bi_unggulan,2026,wajib,administratif,c('BIU-04',usia,le,23)).
teks_syarat('BIU-04','Usia maksimal 23 tahun').
sumber_syarat('BIU-04','S01','entri Bank Indonesia Unggulan').
teks_syarat('BIU-05','TOEFL minimal 500 (atau setara)').
sumber_syarat('BIU-05','S01','entri Bank Indonesia Unggulan').
teks_syarat('BIU-06','atau TOEFL iBT minimal 61').
sumber_syarat('BIU-06','S01','entri Bank Indonesia Unggulan').
teks_syarat('BIU-07','atau TOEFL CBT minimal 173').
sumber_syarat('BIU-07','S01','entri Bank Indonesia Unggulan').
teks_syarat('BIU-08','atau IELTS minimal 6,0').
sumber_syarat('BIU-08','S01','entri Bank Indonesia Unggulan').
syarat('BIU-09',bi_unggulan,2026,wajib,administratif,c('BIU-09',beasiswa_aktif,kosong,[])).
teks_syarat('BIU-09','Tidak sedang menerima beasiswa lain').
sumber_syarat('BIU-09','S01','entri Bank Indonesia Unggulan').
dokumen('BIU-D1',bi_unggulan,2026,'Motivation letter dan rencana karier berbahasa Inggris; dua surat rekomendasi').
teks_syarat('BIU-D1','Motivation letter dan rencana karier berbahasa Inggris; dua surat rekomendasi').
sumber_syarat('BIU-D1','S01','entri Bank Indonesia Unggulan').
syarat('BRN-01',brin_talenta,2026,wajib,akademik,c('BRN-01',ipk,ge,3.0)).
teks_syarat('BRN-01','IPK minimal 3,00').
sumber_syarat('BRN-01','S01','entri BRIN Talenta Riset dan Inovasi').
syarat('BRN-02',brin_talenta,2026,wajib,ekonomi,c('BRN-02',penghasilan_ortu,le,5000000)).
teks_syarat('BRN-02','Penghasilan keluarga maksimal Rp5.000.000 per bulan').
sumber_syarat('BRN-02','S01','entri BRIN Talenta Riset dan Inovasi').
syarat('BRN-03',brin_talenta,2026,wajib,administratif,c('BRN-03',beasiswa_aktif,kosong,[])).
teks_syarat('BRN-03','Tidak menerima beasiswa atau pendanaan lain').
sumber_syarat('BRN-03','S01','entri BRIN Talenta Riset dan Inovasi').
dokumen('BRN-D1',brin_talenta,2026,'Proposal riset; kesediaan pembimbing unit BRIN; rekomendasi dekan/wakil dekan').
teks_syarat('BRN-D1','Proposal riset; kesediaan pembimbing unit BRIN; rekomendasi dekan/wakil dekan').
sumber_syarat('BRN-D1','S01','entri BRIN Talenta Riset dan Inovasi').
syarat('BCB-01',cendekia_baznas,2026,wajib,akademik,c('BCB-01',semester,eq,5)).
teks_syarat('BCB-01','Sedang menempuh semester 5 saat mendaftar').
sumber_syarat('BCB-01','S01','entri Cendekia Baznas').
syarat('BCB-02',cendekia_baznas,2026,wajib,akademik,c('BCB-02',ipk,ge,3.0)).
teks_syarat('BCB-02','IPK minimal 3,00').
sumber_syarat('BCB-02','S01','entri Cendekia Baznas').
syarat('BCB-03',cendekia_baznas,2026,wajib,administratif,c('BCB-03',beasiswa_aktif,kosong,[])).
teks_syarat('BCB-03','Tidak sedang menerima beasiswa lain').
sumber_syarat('BCB-03','S01','entri Cendekia Baznas').
dokumen('BCB-D1',cendekia_baznas,2026,'KTP; KK; transkrip; surat pernyataan; rekomendasi pengurus masjid/tokoh; esai').
teks_syarat('BCB-D1','KTP; KK; transkrip; surat pernyataan; rekomendasi pengurus masjid/tokoh; esai').
sumber_syarat('BCB-D1','S01','entri Cendekia Baznas').
syarat('DBP-01',djarum_plus,2026,wajib,administratif,c('DBP-01',jenjang,dalam,[s1,d4])).
teks_syarat('DBP-01','Mahasiswa aktif S1/D4').
sumber_syarat('DBP-01','S01','entri Djarum Beasiswa Plus').
sumber_syarat('DBP-01','S02','entri Djarum Beasiswa Plus').
syarat('DBP-02',djarum_plus,2026,wajib,akademik,c('DBP-02',semester,eq,4)).
teks_syarat('DBP-02','Sedang menempuh semester IV').
sumber_syarat('DBP-02','S01','entri Djarum Beasiswa Plus').
sumber_syarat('DBP-02','S02','entri Djarum Beasiswa Plus').
syarat('DBP-03',djarum_plus,2026,wajib,akademik,c('DBP-03',ipk,ge,3.0)).
teks_syarat('DBP-03','IPK minimal 3,00 pada semester III dan dipertahankan hingga akhir semester IV').
sumber_syarat('DBP-03','S01','entri Djarum Beasiswa Plus').
sumber_syarat('DBP-03','S02','entri Djarum Beasiswa Plus').
syarat('DBP-04',djarum_plus,2026,wajib,administratif,c('DBP-04',aktif_organisasi,eq,true)).
teks_syarat('DBP-04','Aktif berorganisasi di dalam atau di luar kampus').
sumber_syarat('DBP-04','S01','entri Djarum Beasiswa Plus').
sumber_syarat('DBP-04','S02','entri Djarum Beasiswa Plus').
syarat('DBP-05',djarum_plus,2026,wajib,administratif,c('DBP-05',beasiswa_aktif,kosong,[])).
teks_syarat('DBP-05','Tidak sedang menerima beasiswa dari pihak lain').
sumber_syarat('DBP-05','S01','entri Djarum Beasiswa Plus').
syarat('IKM-01',ikoma_ukt,2026,wajib,ekonomi,c('IKM-01',tidak_mampu_bayar_ukt,eq,true)).
teks_syarat('IKM-01','Benar-benar tidak mampu membayar UKT').
sumber_syarat('IKM-01','S01','entri Bantuan UKT IKOMA ITS').
syarat('IKM-02',ikoma_ukt,2026,wajib,administratif,c('IKM-02',beasiswa_aktif,kosong,[])).
teks_syarat('IKM-02','Tidak menerima beasiswa atau bantuan lain').
sumber_syarat('IKM-02','S01','entri Bantuan UKT IKOMA ITS').
dokumen('IKM-D1',ikoma_ukt,2026,'Menandatangani SPTJM').
teks_syarat('IKM-D1','Menandatangani SPTJM').
sumber_syarat('IKM-D1','S01','entri Bantuan UKT IKOMA ITS').
syarat('JDF-01',jurgen_dormann,2026,wajib,akademik,c('JDF-01',semester,antara,[3,4])).
teks_syarat('JDF-01','Mahasiswa ITS tahun kedua').
sumber_syarat('JDF-01','S01','entri Jürgen Dormann').
syarat('JDF-02',jurgen_dormann,2026,wajib,administratif,c('JDF-02',departemen,dalam,[teknik_elektro,teknik_mesin,fisika])).
teks_syarat('JDF-02','Departemen Teknik Elektro / Teknik Mesin / Fisika').
sumber_syarat('JDF-02','S01','entri Jürgen Dormann').
syarat('JDF-03',jurgen_dormann,2026,wajib,akademik,c('JDF-03',ipk,ge,3.4)).
teks_syarat('JDF-03','IPK minimal 3,40').
sumber_syarat('JDF-03','S01','entri Jürgen Dormann').
syarat('JDF-04',jurgen_dormann,2026,wajib,administratif,c('JDF-04',beasiswa_aktif,kosong,[])).
teks_syarat('JDF-04','Tidak sedang menerima beasiswa lain').
sumber_syarat('JDF-04','S01','entri Jürgen Dormann').
dokumen('JDF-D1',jurgen_dormann,2026,'Motivation letter; rekomendasi dekan/wakil dekan; slip gaji orang tua 3 bulan').
teks_syarat('JDF-D1','Motivation letter; rekomendasi dekan/wakil dekan; slip gaji orang tua 3 bulan').
sumber_syarat('JDF-D1','S01','entri Jürgen Dormann').
syarat('KIP-01',kip_kuliah,2026,wajib,akademik,c('KIP-01',semester,eq,1)).
teks_syarat('KIP-01','Pendaftar adalah mahasiswa baru').
sumber_syarat('KIP-01','S01','entri KIP-Kuliah').
syarat('KIP-02',kip_kuliah,2026,wajib,administratif,c('KIP-02',tahun_lulus_sma,ge,2024)).
teks_syarat('KIP-02','Lulus SMA tahun berjalan atau paling lama 2 tahun sebelumnya').
sumber_syarat('KIP-02','S01','entri KIP-Kuliah').
teks_syarat('KIP-03','Keterbatasan ekonomi dibuktikan (SKTM)').
sumber_syarat('KIP-03','S01','entri KIP-Kuliah').
teks_syarat('KIP-04','atau pemegang KIP / Kartu Keluarga Sejahtera').
sumber_syarat('KIP-04','S01','entri KIP-Kuliah').
teks_syarat('KIP-05','atau terdaftar di DTKS').
sumber_syarat('KIP-05','S01','entri KIP-Kuliah').
syarat('KLC-01',kipk_living_cost,2026,wajib,administratif,c('KLC-01',beasiswa_aktif,memuat,kip_kuliah)).
teks_syarat('KLC-01','Penerima aktif KIP-Kuliah').
sumber_syarat('KLC-01','S01','entri KIP-K Skema 2 Living Cost').
syarat('KLC-02',kipk_living_cost,2026,wajib,administratif,c('KLC-02',skema_kipk,eq,2)).
teks_syarat('KLC-02','KIP-Kuliah Skema 2').
sumber_syarat('KLC-02','S01','entri KIP-K Skema 2 Living Cost').
syarat('KLC-03',kipk_living_cost,2026,wajib,akademik,c('KLC-03',ips,ge,3.0)).
teks_syarat('KLC-03','IPS semester minimal 3').
sumber_syarat('KLC-03','S01','entri KIP-K Skema 2 Living Cost').
syarat('KLC-04',kipk_living_cost,2026,wajib,akademik,c('KLC-04',skem,ge,2.5)).
teks_syarat('KLC-04','Skor SKEM minimal 2,5').
sumber_syarat('KLC-04','S01','entri KIP-K Skema 2 Living Cost').
dokumen('KLC-D1',kipk_living_cost,2026,'Unggah kontrak kinerja KIP-K tiap semester via myITS StudentConnect').
teks_syarat('KLC-D1','Unggah kontrak kinerja KIP-K tiap semester via myITS StudentConnect').
sumber_syarat('KLC-D1','S01','entri KIP-K Skema 2 Living Cost').
syarat('KJM-01',kjmu,2026,wajib,administratif,c('KJM-01',domisili,dalam,[dki_jakarta])).
teks_syarat('KJM-01','Berdomisili di DKI Jakarta (KTP dan KK DKI)').
sumber_syarat('KJM-01','S01','entri KJMU').
syarat('KJM-02',kjmu,2026,wajib,ekonomi,c('KJM-02',terdaftar_dtks,eq,true)).
teks_syarat('KJM-02','Terdaftar di DTKS atau DTKS daerah').
sumber_syarat('KJM-02','S01','entri KJMU').
syarat('KJM-03',kjmu,2026,wajib,administratif,c('KJM-03',beasiswa_aktif,tanpa_sumber_dana,[apbn,apbd])).
teks_syarat('KJM-03','Tidak menerima bantuan pendidikan lain dari APBN/APBD').
sumber_syarat('KJM-03','S01','entri KJMU').
syarat('KJM-04',kjmu,2026,wajib,administratif,c('KJM-04',tahun_lulus_sma,ge,2023)).
teks_syarat('KJM-04','Lulus SMA paling lama 3 tahun sebelumnya').
sumber_syarat('KJM-04','S01','entri KJMU').
syarat('KJM-05',kjmu,2026,wajib,akademik,c('KJM-05',semester,le,4)).
teks_syarat('KJM-05','Mahasiswa on-going maksimal semester 4').
sumber_syarat('KJM-05','S01','entri KJMU').
syarat('KJM-06',kjmu,2026,wajib,administratif,c('KJM-06',jenis_pt,eq,ptn)).
teks_syarat('KJM-06','Diterima di PTN jalur reguler').
sumber_syarat('KJM-06','S01','entri KJMU').
syarat('PTS-01',pemuda_tangguh,2026,wajib,administratif,c('PTS-01',domisili,dalam,[kota_surabaya])).
teks_syarat('PTS-01','Memiliki KTP Surabaya').
sumber_syarat('PTS-01','S01','entri Pemuda Tangguh').
syarat('PTS-02',pemuda_tangguh,2026,wajib,administratif,c('PTS-02',jenis_pt,eq,ptn)).
teks_syarat('PTS-02','Mahasiswa PTN').
sumber_syarat('PTS-02','S01','entri Pemuda Tangguh').
syarat('PTS-03',pemuda_tangguh,2026,prioritas,ekonomi,c('PTS-03',terdaftar_dtks,eq,true)).
teks_syarat('PTS-03','Diutamakan mahasiswa dengan keterbatasan ekonomi').
sumber_syarat('PTS-03','S01','entri Pemuda Tangguh').
dokumen('PTS-D1',pemuda_tangguh,2026,'Surat pernyataan tidak menerima beasiswa sejenis termasuk KIP dan PIP; transkrip dan KRS').
teks_syarat('PTS-D1','Surat pernyataan tidak menerima beasiswa sejenis termasuk KIP dan PIP; transkrip dan KRS').
sumber_syarat('PTS-D1','S01','entri Pemuda Tangguh').
syarat('SYN-01',synergy,2026,wajib,administratif,c('SYN-01',departemen,dalam,[teknik_kimia_industri,teknik_instrumentasi,teknik_fisika,teknik_elektro,teknik_elektro_otomasi,teknik_kimia])).
teks_syarat('SYN-01','Departemen Teknik Kimia Industri / Teknik Instrumentasi / Teknik Fisika / Teknik Elektro / Teknik Elektro Otomasi / Teknik Kimia').
sumber_syarat('SYN-01','S01','entri Synergy Engineering').
syarat('SYN-02',synergy,2026,wajib,akademik,c('SYN-02',ipk,ge,3.0)).
teks_syarat('SYN-02','IPK minimal 3,00 (transkrip semester 1-4)').
sumber_syarat('SYN-02','S01','entri Synergy Engineering').
syarat('SYN-03',synergy,2026,wajib,administratif,c('SYN-03',beasiswa_aktif,kosong,[])).
teks_syarat('SYN-03','Tidak sedang menerima beasiswa lain').
sumber_syarat('SYN-03','S01','entri Synergy Engineering').
dokumen('SYN-D1',synergy,2026,'Video rencana 5 tahun; registrasi myITS StudentConnect; ikatan dinas 2 tahun setelah lulus').
teks_syarat('SYN-D1','Video rencana 5 tahun; registrasi myITS StudentConnect; ikatan dinas 2 tahun setelah lulus').
sumber_syarat('SYN-D1','S01','entri Synergy Engineering').
syarat('TKT-01',tuntas_kaltim,2026,wajib,administratif,c('TKT-01',wni,eq,true)).
teks_syarat('TKT-01','Warga negara Indonesia').
sumber_syarat('TKT-01','S01','entri Tuntas Kaltim').
syarat('TKT-02',tuntas_kaltim,2026,wajib,administratif,c('TKT-02',domisili,dalam,[kalimantan_timur])).
teks_syarat('TKT-02','Berdomisili di Kalimantan Timur (KTP dan KK)').
sumber_syarat('TKT-02','S01','entri Tuntas Kaltim').
syarat('TKT-03',tuntas_kaltim,2026,wajib,akademik,c('TKT-03',ipk,ge,3.0)).
teks_syarat('TKT-03','IPK minimal 3,00').
sumber_syarat('TKT-03','S01','entri Tuntas Kaltim').
syarat('TKT-04',tuntas_kaltim,2026,wajib,administratif,c('TKT-04',beasiswa_aktif,kosong,[])).
teks_syarat('TKT-04','Tidak sedang menerima beasiswa lain').
sumber_syarat('TKT-04','S01','entri Tuntas Kaltim').
syarat('TKU-01',tuntas_kutim,2026,wajib,administratif,c('TKU-01',domisili,dalam,[kab_kutai_timur])).
teks_syarat('TKU-01','Berasal dari Kabupaten Kutai Timur (KTP dan KK)').
sumber_syarat('TKU-01','S01','entri Tuntas Kutai Timur').
syarat('TKU-02',tuntas_kutim,2026,wajib,akademik,c('TKU-02',ipk,ge,3.0)).
teks_syarat('TKU-02','IPK minimal 3,00').
sumber_syarat('TKU-02','S01','entri Tuntas Kutai Timur').
syarat('TKU-03',tuntas_kutim,2026,wajib,administratif,c('TKU-03',beasiswa_aktif,kosong,[])).
teks_syarat('TKU-03','Tidak sedang menerima beasiswa lain').
sumber_syarat('TKU-03','S01','entri Tuntas Kutai Timur').
syarat('ZTE-01',zte,2026,wajib,administratif,c('ZTE-01',departemen,dalam,[teknik_telekomunikasi,teknik_elektro,sistem_informasi])).
teks_syarat('ZTE-01','Mahasiswa Teknik Telekomunikasi / Teknik Elektro / Sistem Informasi').
sumber_syarat('ZTE-01','S01','entri ZTE Indonesia').
syarat('ZTE-02',zte,2026,wajib,akademik,c('ZTE-02',ipk,ge,3.25)).
teks_syarat('ZTE-02','IPK minimal 3,25').
sumber_syarat('ZTE-02','S01','entri ZTE Indonesia').
syarat('ZTE-03',zte,2026,wajib,akademik,c('ZTE-03',nilai_terendah,ge,ord(nilai_huruf,b))).
teks_syarat('ZTE-03','Tidak ada nilai di bawah B').
sumber_syarat('ZTE-03','S01','entri ZTE Indonesia').
syarat('ZTE-04',zte,2026,wajib,administratif,c('ZTE-04',beasiswa_aktif,kosong,[])).
teks_syarat('ZTE-04','Tidak sedang menerima beasiswa lain').
sumber_syarat('ZTE-04','S01','entri ZTE Indonesia').
dokumen('ZTE-D1',zte,2026,'Tidak mengambil cuti akademik selama menerima beasiswa').
teks_syarat('ZTE-D1','Tidak mengambil cuti akademik selama menerima beasiswa').
sumber_syarat('ZTE-D1','S01','entri ZTE Indonesia').
syarat('BCA-KAT',bakti_bca,2026,wajib,campuran,salah_satu([cabang(finansial,semua([c('BCA-09',ipk,ge,3.0),c('BCA-10',memiliki_sktm,eq,true)])),cabang(akademik,semua([c('BCA-11',ipk,ge,3.25),c('BCA-12',sertifikat_akademik,eq,true)])),cabang(non_akademik,semua([c('BCA-13',prestasi_non_akademik,ge,ord(tingkat_prestasi,provinsi))]))])).
teks_syarat('BCA-KAT','Memenuhi salah satu: finansial / akademik / non_akademik').
sumber_syarat('BCA-KAT','S01','entri Bakti BCA').
syarat('BIU-ENG',bi_unggulan,2026,wajib,akademik,salah_satu([cabang(itp,semua([c('BIU-05',toefl_itp,ge,500)])),cabang(ibt,semua([c('BIU-06',toefl_ibt,ge,61)])),cabang(cbt,semua([c('BIU-07',toefl_cbt,ge,173)])),cabang(ielts,semua([c('BIU-08',ielts,ge,6.0)]))])).
teks_syarat('BIU-ENG','Memenuhi salah satu: itp / ibt / cbt / ielts').
sumber_syarat('BIU-ENG','S01','entri Bank Indonesia Unggulan').
syarat('KIP-EKO',kip_kuliah,2026,wajib,ekonomi,salah_satu([cabang(sktm,semua([c('KIP-03',memiliki_sktm,eq,true)])),cabang(kip_kks,semua([c('KIP-04',pemegang_kip_kks,eq,true)])),cabang(dtks,semua([c('KIP-05',terdaftar_dtks,eq,true)]))])).
teks_syarat('KIP-EKO','Memenuhi salah satu: sktm / kip_kks / dtks').
sumber_syarat('KIP-EKO','S01','entri KIP-Kuliah').
