:- encoding(utf8).
/*  ScholarMatch ITS — rule base generik (SWI-Prolog 9)

    Fakta KB (beasiswa/6, syarat/6, bagian_dari/2, ...) dimuat dari facts.pl,
    yang dibangkitkan dari Neo4j/CSV. Berkas ini TIDAK berisi aturan khusus
    per beasiswa: semua aturan membaca atribut, operator, dan nilai syarat.

    Profil mahasiswa  : list Atribut=Nilai, dibuat per permintaan, tidak disimpan.
    Nilai kebenaran   : t (terpenuhi), f (gagal), u (tidak diketahui).
    Konteks evaluasi  : ctx(Profil, Beasiswa).
*/
:- use_module(library(lists)).
:- use_module(library(apply)).
:- use_module(library(pairs)).

% ------------------------------------------------------------------
% 1. Fakta lingkup: semua pengguna adalah mahasiswa S1 ITS (PTN).
% ------------------------------------------------------------------
fakta_lingkup(jenjang, s1).
fakta_lingkup(jenis_pt, ptn).
fakta_lingkup(perguruan_tinggi, its).

% ------------------------------------------------------------------
% 2. Nilai atribut: input pengguna, fakta lingkup, atau fakta turunan.
%    nilai/3 GAGAL (bukan error) bila nilainya tidak diketahui.
% ------------------------------------------------------------------
nilai(P, A, V) :- memberchk(A=V0, P), V0 \== null, !, V = V0.
nilai(_, A, V) :- fakta_lingkup(A, V), !.
nilai(P, A, V) :- turunan(P, A, V).

% Usia diturunkan dari tanggal lahir terhadap tanggal acuan.
turunan(P, usia, U)          :- tanggal_acuan(P, D), usia_pada(P, D, U).
turunan(P, usia_pada(D), U)  :- usia_pada(P, D, U).

tanggal_acuan(P, D) :- memberchk(tanggal_evaluasi=D, P), !.
tanggal_acuan(_, date(Y,M,D)) :-
    get_time(T), stamp_date_time(T, date(Y,M,D,_,_,_,_,_,_), local).

usia_pada(P, date(Y,M,D), U) :-
    memberchk(tanggal_lahir=date(Yl,Ml,Dl), P),
    U0 is Y - Yl,
    (   ( M < Ml ; M =:= Ml, D < Dl ) -> U is U0 - 1 ; U = U0 ).

% Atribut input yang harus diisi agar atribut (turunan) dapat dihitung.
butuh_input(usia, tanggal_lahir) :- !.
butuh_input(usia_pada(_), tanggal_lahir) :- !.
butuh_input(A, A).

% Hierarki wilayah / unit akademik (penutupan refleksif-transitif).
bagian_dari_star(X, X).
bagian_dari_star(X, Z) :- bagian_dari(X, Y), bagian_dari_star(Y, Z).

% ------------------------------------------------------------------
% 3. Evaluasi kondisi dengan logika tiga nilai Kleene (K3).
%    eval(+Ctx, +Kondisi, -Hasil, -Jejak)
% ------------------------------------------------------------------
eval(ctx(P, B), c(Id, A, Op, V), H, atom(Id, A, Op, V, Aktual, H)) :-
    (   nilai(P, A, Aktual)
    ->  cek(Op, Aktual, V, ctx(P, B), H)
    ;   Aktual = tidak_diketahui, H = u
    ).
eval(Ctx, semua(Ks), H, semua(H, Js)) :-
    maplist(eval(Ctx), Ks, Hs, Js), k_dan(Hs, H).
eval(Ctx, salah_satu(Cs), H, salah_satu(H, Js)) :-
    maplist(eval_cabang(Ctx), Cs, Hs, Js), k_atau(Hs, H).

eval_cabang(Ctx, cabang(L, K), H, cabang(L, H, J)) :- eval(Ctx, K, H, J).

% Konjungsi: f mendominasi, lalu u.   Disjungsi: t mendominasi, lalu u.
k_dan(Hs, f) :- memberchk(f, Hs), !.
k_dan(Hs, u) :- memberchk(u, Hs), !.
k_dan(_, t).
k_atau(Hs, t) :- memberchk(t, Hs), !.
k_atau(Hs, u) :- memberchk(u, Hs), !.
k_atau(_, f).

% ------------------------------------------------------------------
% 4. Operator. cek(+Op, +Aktual, +NilaiSyarat, +Ctx, -Hasil)
% ------------------------------------------------------------------
cek(eq,  X, V, _, H) :- !, bool3(sama(X, V), H).
cek(neq, X, V, _, H) :- !, bool3(\+ sama(X, V), H).
cek(ge,  X, V, _, H) :- !, banding(>=, X, V, H).
cek(gt,  X, V, _, H) :- !, banding(>,  X, V, H).
cek(le,  X, V, _, H) :- !, banding(=<, X, V, H).
cek(lt,  X, V, _, H) :- !, banding(<,  X, V, H).
cek(antara, X, [Lo,Hi], _, H) :- !,
    ( number(X) -> bool3((X >= Lo, X =< Hi), H) ; H = u ).
cek(dalam, X, Vs, _, H) :- !,
    bool3((member(V, Vs), bagian_dari_star(X, V)), H).
cek(tidak_dalam, X, Vs, _, H) :- !,
    bool3(\+ (member(V, Vs), bagian_dari_star(X, V)), H).
cek(kosong, Aktif, _, ctx(_, B), H) :- !,          % "tidak menerima beasiswa lain"
    exclude(==(B), Aktif, Lain), bool3(Lain == [], H).
cek(memuat, Aktif, V, _, H) :- !, bool3(memberchk(V, Aktif), H).
cek(tanpa_sumber_dana, Aktif, Dana, ctx(_, B), H) :- !,
    exclude(==(B), Aktif, Lain),
    (   member(A, Lain), beasiswa(A, _, _, SD, _, _), memberchk(SD, Dana) -> H = f
    ;   member(A, Lain), \+ beasiswa(A, _, _, _, _, _)                    -> H = u
    ;   H = t ).

bool3(G, t) :- call(G), !.
bool3(_, f).

sama(X, V) :- X == V, !.
sama(X, V) :- number(X), number(V), X =:= V.

banding(Op, X, ord(Skala, V), H) :- !,
    (   skala(Skala, X, RX), skala(Skala, V, RV) -> bool3(call(Op, RX, RV), H) ; H = u ).
banding(Op, X, V, H) :- number(X), number(V), !, bool3(call(Op, X, V), H).
banding(_, _, _, u).                                % tipe tidak cocok -> tidak diketahui

% ------------------------------------------------------------------
% 5. Eksklusivitas antarbeasiswa
% ------------------------------------------------------------------
eksklusif(A, B) :- eksklusif_dengan(A, B, _).
eksklusif(A, B) :- eksklusif_dengan(B, A, _).       % relasi simetris

% Syarat implisit untuk beasiswa yang punya pasangan eksklusif.
syarat_eksklusif(ctx(P, B), H, eksklusif(B, Dgn, H)) :-
    (   nilai(P, beasiswa_aktif, Aktif)
    ->  (   member(A, Aktif), eksklusif(B, A) -> H = f, Dgn = A ; H = t, Dgn = '-' )
    ;   H = u, Dgn = tidak_diketahui ).

% Beasiswa yang mensyaratkan "tidak menerima beasiswa lain".
melarang_beasiswa_lain(B) :-
    periode_aktif(Per), syarat(_, B, Per, wajib, _, K), menyebut(K, beasiswa_aktif, kosong), !.

% konflik(+Aktif, ?Lain, -Alasan): Lain tidak boleh diterima bersama Aktif.
konflik(A, B, eksplisit) :- eksklusif(A, B).
konflik(A, B, syarat_beasiswa_tujuan) :-
    beasiswa(B, _, _, _, _, _), B \== A, melarang_beasiswa_lain(B).
konflik(A, B, ketentuan_beasiswa_aktif) :-
    melarang_beasiswa_lain(A), beasiswa(B, _, _, _, _, _), B \== A.
konflik(A, B, sumber_dana) :-
    beasiswa(A, _, _, SD, _, _), periode_aktif(Per),
    syarat(_, B, Per, wajib, _, K), menyebut_nilai(K, tanpa_sumber_dana, Dana),
    memberchk(SD, Dana), B \== A.

menyebut(c(_, A, Op, _), A, Op).
menyebut(semua(Ks), A, Op)      :- member(K, Ks), menyebut(K, A, Op).
menyebut(salah_satu(Cs), A, Op) :- member(cabang(_, K), Cs), menyebut(K, A, Op).
menyebut_nilai(c(_, _, Op, V), Op, V).
menyebut_nilai(semua(Ks), Op, V)      :- member(K, Ks), menyebut_nilai(K, Op, V).
menyebut_nilai(salah_satu(Cs), Op, V) :- member(cabang(_, K), Cs), menyebut_nilai(K, Op, V).

% ------------------------------------------------------------------
% 6. Status kelayakan
%    hasil(IdSyarat, Jenis, Nilai, Jejak); Jenis = wajib | prioritas
% ------------------------------------------------------------------
evaluasi(P, B, Hasil) :-
    periode_aktif(Per),
    findall(hasil(S, J, H, T),
            ( syarat(S, B, Per, J, _, K), eval(ctx(P, B), K, H, T) ),
            Hs),
    (   eksklusif(B, _)
    ->  syarat_eksklusif(ctx(P, B), HE, TE), Hasil = [hasil(eksklusif, wajib, HE, TE)|Hs]
    ;   Hasil = Hs ).

status(P, B, Status) :- status(P, B, Status, _).
status(P, B, Status, Hasil) :-
    beasiswa(B, _, _, _, _, _),
    evaluasi(P, B, Hasil),
    findall(H, member(hasil(_, wajib, H, _), Hasil), Ws),
    (   Ws == [] -> Status = perlu_verifikasi_manual    % tak ada syarat yang bisa dievaluasi
    ;   k_dan(Ws, K), status_dari(K, Status) ).

status_dari(t, layak).
status_dari(f, tidak_layak).
status_dari(u, belum_dapat_diputuskan).

% ------------------------------------------------------------------
% 7. Penjelasan
% ------------------------------------------------------------------
syarat_dengan(P, B, Nilai, Ids) :-
    status(P, B, _, Hasil),
    findall(S, member(hasil(S, wajib, Nilai, _), Hasil), Ids).

% Data yang kurang HANYA dicari bila status belum dapat diputuskan:
% jika sudah ada syarat gagal, data tambahan tidak akan mengubah status.
data_kurang(P, B, Atribut) :-
    status(P, B, S, Hasil),
    (   S == belum_dapat_diputuskan
    ->  findall(I, ( member(hasil(_, wajib, u, T), Hasil), input_kurang(T, I) ), Is),
        sort(Is, Atribut)
    ;   Atribut = [] ).

input_kurang(atom(_, A, _, _, tidak_diketahui, u), I) :- butuh_input(A, I).
input_kurang(semua(u, Ts), I)       :- member(T, Ts), input_kurang(T, I).
input_kurang(salah_satu(u, Ts), I)  :- member(T, Ts), input_kurang(T, I).
input_kurang(cabang(_, u, T), I)    :- input_kurang(T, I).
input_kurang(eksklusif(_, tidak_diketahui, u), beasiswa_aktif).

% Data yang paling banyak "membuka" status belum dapat diputuskan.
data_berpengaruh(P, Peringkat) :-
    findall(I, ( beasiswa(B, _, _, _, _, _), data_kurang(P, B, Is), member(I, Is) ), All),
    msort(All, Sorted), clumped(Sorted, Pasangan),
    findall(N-I, member(I-N, Pasangan), NI),
    sort(1, @>=, NI, Peringkat).

% ------------------------------------------------------------------
% 8. Penalaran hipotetis (what-if): semester berikutnya, IPK tetap.
% ------------------------------------------------------------------
ganti(P, A, V, [A=V|P1]) :- exclude([K=_]>>(K == A), P, P1).

tambah_bulan(date(Y,M,D), N, date(Y2,M2,D2)) :-
    T is (Y*12 + M - 1) + N, Y2 is T // 12, M2 is T mod 12 + 1,
    D2 is min(D, 28).

semester_berikutnya(P, P2) :-
    nilai(P, semester, S), S1 is S + 1,
    ganti(P, semester, S1, P1),
    tanggal_acuan(P, D), tambah_bulan(D, 6, D2),
    ganti(P1, tanggal_evaluasi, D2, P2).
