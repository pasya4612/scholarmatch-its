:- encoding(utf8).
/*  Uji unit rule engine (plunit).  Jalankan:
        swipl -g run_tests -t halt engine/tests.pl
    Uji ini memeriksa perilaku ATURAN. Evaluasi akurasi terhadap ground truth
    (min. 12 kasus) dilakukan pada tahap Test & Evaluate.
*/
:- prolog_load_context(directory, Dir), asserta(user:file_search_path(sm, Dir)).
:- ensure_loaded(sm(main)).
:- use_module(library(plunit)).

basis(P) :-   % profil lengkap untuk Djarum Beasiswa Plus
    P = [tanggal_evaluasi=date(2026,12,7), semester=4, ipk=3.00,
         aktif_organisasi=true, beasiswa_aktif=[]].

:- begin_tests(kleene).
test(dan) :- k_dan([t,u,t], u), k_dan([t,f,u], f), k_dan([t,t], t).
test(atau) :- k_atau([f,u,f], u), k_atau([f,t,u], t), k_atau([f,f], f).
:- end_tests(kleene).

:- begin_tests(batas_nilai).
test(ipk_tepat_3_00) :- basis(P), status(P, djarum_plus, layak).
test(ipk_2_99) :- basis(P0), ganti(P0, ipk, 2.99, P),
    status(P, djarum_plus, tidak_layak), syarat_dengan(P, djarum_plus, f, ['DBP-03']).
test(semester_3_vs_4) :- basis(P0), ganti(P0, semester, 3, P),
    status(P, djarum_plus, tidak_layak), status(P0, djarum_plus, layak).
test(sks_gt_40_strict) :-
    P = [tanggal_evaluasi=date(2026,12,7), semester=4, ipk=3.1, sks=40,
         tanggal_lahir=date(2005,1,1), beasiswa_aktif=[]],
    status(P, bi_reguler, tidak_layak), ganti(P, sks, 41, P2), status(P2, bi_reguler, layak).
:- end_tests(batas_nilai).

:- begin_tests(tiga_nilai).
test(data_kosong_belum_diputuskan) :-
    P = [semester=4, aktif_organisasi=true, beasiswa_aktif=[]],
    status(P, djarum_plus, belum_dapat_diputuskan), data_kurang(P, djarum_plus, [ipk]).
test(gagal_mengalahkan_tidak_diketahui) :-        % domisili kosong, tetapi eksklusivitas gagal
    P = [semester=4, beasiswa_aktif=[kip_kuliah]],
    status(P, pemuda_tangguh, tidak_layak), data_kurang(P, pemuda_tangguh, []).
test(tidak_minta_data_jika_sudah_gagal) :-
    P = [semester=3], status(P, djarum_plus, tidak_layak), data_kurang(P, djarum_plus, []).
test(prioritas_tidak_memengaruhi_status) :-     % BI Reguler: semester 4 hanya "diutamakan"
    P = [tanggal_evaluasi=date(2026,12,7), semester=6, ipk=3.1, sks=100,
         tanggal_lahir=date(2005,1,1), beasiswa_aktif=[]],
    status(P, bi_reguler, layak).
:- end_tests(tiga_nilai).

:- begin_tests(turunan).
test(usia_per_tanggal_acuan) :-
    usia_pada([tanggal_lahir=date(2004,1,1)], date(2025,12,31), 21),
    usia_pada([tanggal_lahir=date(2003,12,31)], date(2025,12,31), 22),
    usia_pada([tanggal_lahir=date(2004,12,31)], date(2025,12,30), 20).
test(usia_tanpa_tanggal_lahir_tidak_diketahui) :-
    \+ nilai([semester=3], usia_pada(date(2025,12,31)), _).
test(hierarki_wilayah, [nondet]) :-
    bagian_dari_star(kab_kutai_timur, kalimantan_timur),
    \+ bagian_dari_star(kota_surabaya, kalimantan_timur).
test(hierarki_prodi_ke_departemen, [nondet]) :-
    eval(ctx([departemen=teknik_telekomunikasi], jurgen_dormann),
         c(x, departemen, dalam, [teknik_elektro, teknik_mesin, fisika]), t, _).
test(skala_ordinal, [nondet]) :-
    eval(ctx([nilai_terendah=bc], zte), c(x, nilai_terendah, ge, ord(nilai_huruf, b)), f, _),
    eval(ctx([nilai_terendah=ab], zte), c(x, nilai_terendah, ge, ord(nilai_huruf, b)), t, _).
:- end_tests(turunan).

:- begin_tests(disjungsi).
syarat_inggris(K) :- syarat('BIU-ENG', bi_unggulan, 2026, wajib, _, K).
test(salah_satu_terpenuhi, [nondet]) :- syarat_inggris(K), eval(ctx([ielts=6.5], bi_unggulan), K, t, _).
test(sebagian_diketahui, [nondet]) :- syarat_inggris(K), eval(ctx([toefl_itp=480], bi_unggulan), K, u, _).
test(semua_gagal, [nondet]) :- syarat_inggris(K),
    eval(ctx([toefl_itp=480, toefl_ibt=50, toefl_cbt=150, ielts=5.5], bi_unggulan), K, f, _).
test(kategori_bakti_bca) :-
    P = [tanggal_evaluasi=date(2026,12,7), semester=3, ipk=3.30, wni=true, status_menikah=belum,
         tanggal_lahir=date(2005,3,10), status_bekerja=false, sertifikat_akademik=true,
         beasiswa_aktif=[]],
    status(P, bakti_bca, layak).
:- end_tests(disjungsi).

:- begin_tests(eksklusivitas).
test(simetris, [nondet]) :- eksklusif(kip_kuliah, pemuda_tangguh), eksklusif(pemuda_tangguh, kip_kuliah).
test(sumber_dana_apbn) :- status([semester=2, beasiswa_aktif=[kip_kuliah]], kjmu, tidak_layak).
test(mensyaratkan_beasiswa_lain) :-
    P = [beasiswa_aktif=[kip_kuliah], skema_kipk=2, ips=3.1, skem=3.0],
    status(P, kipk_living_cost, layak).
test(beasiswa_sendiri_tidak_dihitung) :-       % penerima perpanjangan
    basis(P0), ganti(P0, beasiswa_aktif, [djarum_plus], P), status(P, djarum_plus, layak).
:- end_tests(eksklusivitas).

:- begin_tests(konsistensi).
test(deterministik_dan_urutan_input) :-
    basis(P), reverse(P, R),
    findall(B-S, status(P, B, S), L1), findall(B-S, status(R, B, S), L2),
    findall(B-S, status(P, B, S), L3),
    L1 == L2, L1 == L3.
test(periode_lain_diabaikan,
     [setup(user:assertz(syarat(tmp, djarum_plus, 2027, wajib, akademik, c(tmp, ipk, ge, 3.9)))),
      cleanup(user:retract(syarat(tmp, djarum_plus, 2027, _, _, _)))]) :-
    basis(P), status(P, djarum_plus, layak).
test(tanpa_syarat_terevaluasi,
     [setup(user:assertz(beasiswa(tmp_b, 'Tmp', ikoma_its, internal, false, 2026))),
      cleanup(user:retract(beasiswa(tmp_b, _, _, _, _, _)))]) :-
    status([], tmp_b, perlu_verifikasi_manual).
:- end_tests(konsistensi).
