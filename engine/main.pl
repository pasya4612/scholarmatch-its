:- encoding(utf8).
/*  Titik masuk: swipl engine/main.pl
    Memuat fakta hasil ekspor KB, rule base, dan predikat CQ.
*/
:- initialization(true).
:- prolog_load_context(directory, Dir),
   asserta(user:file_search_path(sm, Dir)).
:- ensure_loaded(sm(facts)).
:- ensure_loaded(sm(rules)).
:- ensure_loaded(sm(cq)).
:- ensure_loaded(sm(scenarios)).
:- set_stream(user_output, encoding(utf8)).
