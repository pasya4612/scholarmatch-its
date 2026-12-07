:- encoding(utf8).
/*  Demonstrasi skenario dan competency question.
        swipl engine/demo.pl            (mencetak semua)
        swipl -g "demo(s4)" -t halt engine/demo.pl
*/
:- prolog_load_context(directory, Dir), asserta(user:file_search_path(sm, Dir)).
:- ensure_loaded(sm(main)).

demo(S) :-
    skenario(S, Judul, P), format('== ~w: ~w ==~n', [S, Judul]),
    format('Profil: ~w~n~n', [P]), rekap(P), nl.

tampil(S, B) :- profil(S, P), jelaskan(P, B), nl.

cq_demo :-
    profil(s1, P1), cq1(P1, L1), format('CQ1 (s1) layak: ~w~n', [L1]),
    cq2(P1, bakti_bca, St, G), format('CQ2 (s1, bakti_bca): ~w, syarat gagal ~w~n', [St, G]),
    profil(s3_proposal, P3), cq3(P3, djarum_plus, K3),
    format('CQ3 (s3 proposal, djarum_plus) data kurang: ~w~n', [K3]),
    cq4([departemen=teknik_telekomunikasi], D4),
    include([_-khusus]>>true, D4, Kh), pairs_keys(Kh, KhB), length(D4, N4),
    format('CQ4 (departemen=teknik_telekomunikasi): ~d terbuka; khusus untuk departemen ini: ~w~n', [N4, KhB]),
    profil(s4, P4), cq5(P4, D5), length(D5, N5),
    findall(B-R, ( member(B-L, D5), findall(X, member(_-X, L), R) ), D5r),
    format('CQ5 (s4, beasiswa aktif kip_kuliah): ~d beasiswa bentrok~n', [N5]),
    forall(( member(B-R, D5r), R \== [syarat_beasiswa_tujuan] ), format('     ~w: ~w~n', [B, R])),
    format('     (~d lainnya: syarat_beasiswa_tujuan = "tidak menerima beasiswa lain")~n',
           [N5 - 2]),
    cq6(P1, C6), format('CQ6 (s1, semester 5, IPK tetap) perubahan: ~w~n', [C6]),
    cq7(bakti_bca, usia, [bukti(Id, Tx, Jd, Lok, _, Ak)|_]), teks_nilai(Ak, AkS),
    format('CQ7 (bakti_bca, usia): ~w "~w" <- ~w, ~w (diakses ~w)~n', [Id, Tx, Jd, Lok, AkS]),
    data_berpengaruh(P1, DB), format('Data berpengaruh (s1): ~w~n', [DB]).

semua :-
    forall(member(S, [s1, s2, s3_proposal, s3, s4, s5]), demo(S)),
    forall(member(S-B, [s1-djarum_plus, s1-bi_unggulan, s1-bi_reguler, s2-cendekia_baznas, s2-zte,
                        s3_proposal-djarum_plus, s3-djarum_plus, s4-djarum_plus, s4-pemuda_tangguh,
                        s4-kjmu, s5-bakti_bca, s5-tuntas_kaltim, s5-jurgen_dormann]),
           ( format('-- ~w / ~w --~n', [S, B]), tampil(S, B) )),
    cq_demo.

:- initialization((semua, halt), main).
