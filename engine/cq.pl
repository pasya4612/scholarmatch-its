:- encoding(utf8).
/*  ScholarMatch ITS — predikat competency question (CQ1–CQ7),
    pencetak penjelasan untuk CLI, dan antarmuka JSON untuk backend Python.
*/
:- use_module(library(http/json)).
:- use_module(library(aggregate)).

% CQ1  Beasiswa apa saja yang layak dilamar mahasiswa X?
cq1(P, Layak) :-
    findall(B, status(P, B, layak), Layak).

% CQ2  Apakah X layak untuk Y? Jika tidak, syarat mana yang gagal?
cq2(P, B, Status, Gagal) :-
    status(P, B, Status), syarat_dengan(P, B, f, Gagal).

% CQ3  Data apa yang masih kurang agar kelayakan X untuk Y bisa diputuskan?
cq3(P, B, Kurang) :-
    data_kurang(P, B, Kurang).

% CQ4  Beasiswa apa yang terbuka untuk departemen D / domisili R?
%      Evaluasi parsial: profil hanya berisi kriteria; "terbuka" = tidak gagal.
%      khusus = punya syarat pada atribut itu dan terpenuhi; umum = tanpa batasan.
cq4(Kriteria, Daftar) :-
    Kriteria = [A=_],
    findall(B-Jenis,
            ( status(Kriteria, B, S), S \== tidak_layak,
              (   periode_aktif(Per), syarat(_, B, Per, wajib, _, K), menyebut(K, A, _)
              ->  Jenis = khusus ; Jenis = umum ) ),
            Daftar).

% CQ5  Beasiswa mana yang tidak boleh diterima bersamaan dengan beasiswa aktif X?
cq5(P, Daftar) :-
    nilai(P, beasiswa_aktif, Aktif),
    findall(B-(A-Alasan), ( member(A, Aktif), konflik(A, B, Alasan) ), L0),
    sort(L0, L), group_pairs_by_key(L, Daftar).

% CQ6  Beasiswa apa yang bisa dilamar X semester berikutnya jika IPK tetap?
cq6(P, Perubahan) :-
    semester_berikutnya(P, P2),
    findall(B-(S1->S2), ( status(P, B, S1), status(P2, B, S2), S1 \== S2 ), Perubahan).
cq6_layak(P, Layak) :-
    semester_berikutnya(P, P2), cq1(P2, Layak).

% CQ7  Dari sumber mana syarat Z pada beasiswa Y berasal?
cq7(B, Atribut, Bukti) :-
    periode_aktif(Per),
    findall(bukti(Id, Teks, Judul, Lokasi, Url, Diakses),
            ( syarat(_, B, Per, _, _, K), atom_syarat(K, c(Id, Atr, _, _)),
              (Atr == Atribut ; Atr = usia_pada(_), Atribut == usia),
              teks_syarat(Id, Teks), sumber_syarat(Id, S, Lokasi),
              sumber(S, Judul, _, Url, Diakses, _) ),
            Bukti).

atom_syarat(c(I,A,O,V), c(I,A,O,V)).
atom_syarat(semua(Ks), C)      :- member(K, Ks), atom_syarat(K, C).
atom_syarat(salah_satu(Cs), C) :- member(cabang(_, K), Cs), atom_syarat(K, C).

% ==================================================================
% Pencetak penjelasan (dipakai di CLI dan untuk dokumentasi)
% ==================================================================
label_status(layak, 'LAYAK').
label_status(tidak_layak, 'TIDAK LAYAK').
label_status(belum_dapat_diputuskan, 'BELUM DAPAT DIPUTUSKAN').
label_status(perlu_verifikasi_manual, 'PERLU VERIFIKASI MANUAL').
label_hasil(t, 'terpenuhi').
label_hasil(f, 'GAGAL').
label_hasil(u, 'tidak diketahui').

teks_nilai(tidak_diketahui, '(belum diisi)') :- !.
teks_nilai(true, ya) :- !.
teks_nilai(false, tidak) :- !.
teks_nilai(date(Y,M,D), S) :- !, format(atom(S), '~d-~|~`0t~d~2+-~|~`0t~d~2+', [Y,M,D]).
teks_nilai(L, S) :- is_list(L), !, maplist(teks_nilai, L, Ls), atomic_list_concat(Ls, ', ', S0),
                    format(atom(S), '[~w]', [S0]).
teks_nilai(X, X).

nama_atribut(usia_pada(D), S) :- !, teks_nilai(D, DS), format(atom(S), 'usia per ~w', [DS]).
nama_atribut(A, A).

jelaskan(P, B) :-
    beasiswa(B, Nama, _, _, _, _),
    status(P, B, Status, Hasil),
    label_status(Status, LS),
    format('~w~n  Status: ~w~n', [Nama, LS]),
    forall(member(hasil(S, wajib, H, T), Hasil), cetak_hasil(S, H, T, '  ')),
    forall(member(hasil(S, prioritas, H, T), Hasil),
           ( label_hasil(H, LH), teks_syarat(S, Tx),
             format('  (prioritas, tidak memengaruhi status) ~w: ~w~n', [Tx, LH]) )),
    data_kurang(P, B, Kurang),
    (   Kurang == [] -> true ; format('  Data yang perlu dilengkapi: ~w~n', [Kurang]) ).

cetak_hasil(eksklusif, H, eksklusif(B, Dgn, H), Ind) :- !,
    label_hasil(H, LH), teks_nilai(Dgn, DS),
    format('~w[~w] Tidak menerima beasiswa yang eksklusif dengan ~w (bentrok: ~w)~n', [Ind, LH, B, DS]).
cetak_hasil(S, H, T, Ind) :-
    label_hasil(H, LH), teks_syarat(S, Tx),
    findall(Src, sumber_syarat(S, Src, _), Srcs), atomic_list_concat(Srcs, ',', SrcA),
    (   T = atom(_, A, _, _, Akt, _)
    ->  nama_atribut(A, AN), teks_nilai(Akt, AS),
        format('~w[~w] ~w ~w — ~w = ~w  {~w}~n', [Ind, LH, S, Tx, AN, AS, SrcA])
    ;   format('~w[~w] ~w ~w  {~w}~n', [Ind, LH, S, Tx, SrcA]),
        T = salah_satu(_, Cabang),
        forall(member(cabang(L, HC, semua(_, Atoms)), Cabang),
               ( label_hasil(HC, LC), format('~w    cabang ~w: ~w~n', [Ind, L, LC]),
                 forall(member(atom(I, A2, _, _, Ak2, H2), Atoms),
                        ( label_hasil(H2, L2), teks_syarat(I, Tx2), nama_atribut(A2, AN2),
                          teks_nilai(Ak2, AS2),
                          format('~w      [~w] ~w — ~w = ~w~n', [Ind, L2, Tx2, AN2, AS2]) )) ))
    ).

rekap(P) :-
    forall(member(S, [layak, belum_dapat_diputuskan, tidak_layak, perlu_verifikasi_manual]),
           ( findall(B, status(P, B, S), Bs),
             (   Bs == [] -> true
             ;   label_status(S, LS), length(Bs, N),
                 format('~w (~d): ~w~n', [LS, N, Bs]) ) )).

% ==================================================================
% Antarmuka JSON untuk backend Python (PySwip)
% ==================================================================
% laporan_json(+JsonMasuk, -JsonKeluar): atom -> atom
laporan_json(In, Out) :-
    atom_json_dict(In, D, []),
    profil_dari_dict(D, P),
    laporan(P, R),
    with_output_to(string(S), json_write_dict(current_output, R, [width(0)])),
    atom_string(Out, S).

profil_dari_dict(D, P) :-
    dict_pairs(D, _, Pairs),
    foldl(tambah_pasangan, Pairs, [], P).

tambah_pasangan(_K-V, P0, P) :-
    (   V == null ; V == "" ; V == '' ), !, P = P0.
tambah_pasangan(K-V, P0, [K=V2|P0]) :-
    tipe_atribut(K, Tipe), konversi(Tipe, V, V2), !.
tambah_pasangan(_, P, P).                                % kunci tak dikenal diabaikan

tipe_atribut(tanggal_evaluasi, tanggal) :- !.
tipe_atribut(K, T) :- atribut(K, _, T, _, _).

konversi(angka, V, V)   :- number(V).
konversi(bulat, V, V)   :- integer(V).
konversi(boolean, V, V) :- memberchk(V, [true, false]).
konversi(tanggal, V, date(Y,M,D)) :-
    atom_string(A, V), atomic_list_concat([Ys,Ms,Ds], '-', A),
    atom_number(Ys, Y), atom_number(Ms, M), atom_number(Ds, D).
konversi(daftar_beasiswa, V, L) :- is_list(V), maplist([S,A]>>atom_string(A, S), V, L),
    forall(member(B, L), beasiswa(B, _, _, _, _, _)).
konversi(wilayah, V, A)       :- atom_string(A, V), entitas(A, _, _).
konversi(unit_akademik, V, A) :- atom_string(A, V), entitas(A, _, _).
konversi(T, V, A) :- atom(T), sub_atom(T, 0, _, _, 'pilihan:'), atom_string(A, V).
konversi(T, V, A) :- atom(T), sub_atom(T, 0, _, _, 'ordinal:'), atom_string(A, V).

laporan(P, _{ringkasan: Ringkas, beasiswa: Items, data_berpengaruh: DB, semester_depan: SD}) :-
    findall(I, ( beasiswa(B, _, _, _, _, _), item_json(P, B, I) ), Items),
    findall(S-N, ( member(S, [layak, belum_dapat_diputuskan, tidak_layak, perlu_verifikasi_manual]),
                   aggregate_all(count, status(P, _, S), N) ), SN),
    dict_pairs(Ringkas, _, SN),
    data_berpengaruh(P, Rank),
    findall(_{atribut: A, label: L, pertanyaan: Q, jumlah: N},
            ( member(N-A, Rank), atribut(A, L, _, _, Q) ), DB),
    (   catch(cq6(P, Ch), _, fail)
    ->  findall(_{id: B, nama: Nm, sekarang: S1, berikutnya: S2},
                ( member(B-(S1->S2), Ch), beasiswa(B, Nm, _, _, _, _) ), SD)
    ;   SD = [] ).

item_json(P, B, _{id: B, nama: Nama, penyedia: PNama, jenis_penyedia: PJenis, ikatan_dinas: ID,
                  status: Status, syarat: Sy, prioritas: Pr, dokumen: Dok, data_kurang: DK}) :-
    beasiswa(B, Nama, Pen, _, ID, _), penyedia(Pen, PNama, PJenis),
    status(P, B, Status, Hasil),
    findall(J, ( member(hasil(S, wajib, H, T), Hasil), hasil_json(S, H, T, J) ), Sy),
    findall(J, ( member(hasil(S, prioritas, H, T), Hasil), hasil_json(S, H, T, J) ), Pr),
    periode_aktif(Per),
    findall(Tx, dokumen(_, B, Per, Tx), Dok),
    data_kurang(P, B, DK0),
    findall(_{atribut: A, label: L, pertanyaan: Q}, ( member(A, DK0), atribut(A, L, _, _, Q) ), DK).

hasil_json(eksklusif, H, eksklusif(_, Dgn, H), _{id: eksklusif, teks: Tx, hasil: H, aktual: DS, sumber: Src}) :- !,
    teks_nilai(Dgn, DS),
    Tx = 'Tidak sedang menerima beasiswa yang dinyatakan eksklusif',
    findall(_{id: S, lokasi: L}, ( eksklusif_dengan(_, _, _), sumber_eksklusif(_, _, S, L) ), Src0),
    sort(Src0, Src).
hasil_json(S, H, T, _{id: S, teks: Tx, hasil: H, atribut: AN, aktual: AS, sumber: Src, cabang: Cb}) :-
    teks_syarat(S, Tx),
    findall(_{id: Sid, judul: Jd, lokasi: L, url: U},
            ( sumber_syarat(S, Sid, L), sumber(Sid, Jd, _, U, _, _) ), Src),
    (   T = atom(_, A, _, _, Akt, _)
    ->  nama_atribut(A, AN), teks_nilai(Akt, AS), Cb = []
    ;   AN = '', AS = '',
        T = salah_satu(_, Cabang),
        findall(_{label: L, hasil: HC, atom: As},
                ( member(cabang(L, HC, semua(_, Atoms)), Cabang),
                  findall(_{teks: Tx2, hasil: H2, atribut: AN2, aktual: AS2},
                          ( member(atom(I, A2, _, _, Ak2, H2), Atoms), teks_syarat(I, Tx2),
                            nama_atribut(A2, AN2), teks_nilai(Ak2, AS2) ), As) ),
                Cb) ).
