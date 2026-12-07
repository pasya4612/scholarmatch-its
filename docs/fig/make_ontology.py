from svgkit import SVG

s = SVG(1040, 600)
OR = "#d9731f"
GREEN, GH = "#4c9a52", "#d8efd6"

s.box(300, 8, 240, "Provider", ["⊒ CentralGovernment, RegionalGovernment,",
                                  "PrivateIndustry, Foundation, ITSInternal,",
                                  "StateInstitution  (AllDisjointClasses)"], head="#d6e5f6", border="#4f7fb8")
s.box(10, 128, 205, "Student", ["gpa, lastSemesterGpa : decimal", "semester : integer", "birthDate : dateTime",
                                "activeInOrganization : boolean", "parentIncome : decimal"],
      head="#e4def6", border="#7d6bb3", sub="(profil, tidak disimpan)")
s.box(330, 128, 180, "Scholarship", ["name : string", "period : integer", "fundingSource : string",
                                     "bondedService : boolean"], head="#fde7a9", border="#c99a1e")
s.box(630, 128, 200, "Requirement", ["kind : wajib | prioritas | dokumen", "period : integer", "text : string"],
      head=GH, border=GREEN)
s.box(895, 128, 138, "Source", ["url : anyURI", "accessDate : dateTime", "⊒ OfficialITSSource,", "   NewsSource"],
      head="#f9dccb", border="#c97a4a")
s.box(420, 300, 175, "DisjunctiveRequirement", ["≥ 2 hasAlternative"], head="#eaf6e8", border=GREEN, title_size=10.5)
s.box(680, 300, 215, "AtomicRequirement", ["onAttribute, operator, value, parameter",
                                           "branch (jika anggota disjungsi)",
                                           "⊒ Academic | Administrative | Economic",
                                           "   (AllDisjointClasses)"], head="#eaf6e8", border=GREEN)
s.box(905, 300, 128, "DocumentRequirement", ["checklist; tidak", "dievaluasi otomatis"], head="#eaf6e8",
      border=GREEN, title_size=9.6)
s.box(560, 470, 180, "Attribute", ["30 individu: ipk, semester,", "domisili, penghasilan_ortu, ..."])
s.box(790, 470, 240, "Place", ["Region ⊒ Country, Province, RegencyCity",
                               "AcademicUnit ⊒ Institution, Faculty,",
                               "   Department, StudyProgram"], head="#d5eef0", border="#3f8f95")
s.box(10, 300, 390, "Kelas terdefinisi (diklasifikasi otomatis oleh HermiT)",
      ["NeedBasedScholarship ≡ ∃involvesRequirement.EconomicRequirement",
       "RegionalScholarship ≡ ∃providedBy.RegionalGovernment",
       "DepartmentRestricted ≡ ∃involvesRequirement.(∃refersTo.AcademicUnit)",
       "DomicileRestricted ≡ ∃involvesRequirement.(∃refersTo.Region)",
       "BondedScholarship ≡ bondedService value true",
       "ScholarshipRequiringOther ≡ ∃involvesReq.(∃refersTo.Scholarship)"],
      head="#f2f4f7", border="#9aa6b2", dashed=True, line_size=8.8, title_size=10)

# relasi
s.path("M215,163 H328"); s.text(271, 157, "receives", 9)
s.path("M215,200 H328", color=OR, dashed=True, marker="arrow_or"); s.text(271, 215, "status kelayakan*", 8.6, color=OR)
s.path("M420,128 V86"); s.text(426, 111, "providedBy (functional)", 8.6, anchor="start")
s.path("M372,218 C372,262 468,262 468,220"); s.text(420, 272, "exclusiveWith", 8.6); s.text(420, 284, "(symmetric, irreflexive)", 8.6)
s.path("M510,173 H628"); s.text(569, 166, "hasRequirement", 9)
s.path("M830,166 H893"); s.text(862, 159, "sourcedFrom", 8.2)
s.path("M595,330 H678"); s.text(636, 323, "hasAlternative", 8.6)
s.path("M715,392 V468"); s.text(709, 440, "onAttribute", 8.6, anchor="end")
s.path("M850,392 V468"); s.text(856, 440, "refersTo (Place | Scholarship)", 8.6, anchor="start")
s.path("M880,546 C880,588 1000,588 1000,548"); s.text(940, 596, "partOf (transitive)", 8.6)
s.path("M205,300 L328,214", color="#8a96a3", dashed=True, marker="arrow_gr")
# pewarisan (bus)
s.add(f'<path d="M507,300 V262 H969 V300 M787,300 V262" fill="none" stroke="{GREEN}" stroke-width="1.2"/>')
s.add(f'<path d="M730,262 V206" fill="none" stroke="{GREEN}" stroke-width="1.2" marker-end="url(#tri)"/>')

# legenda
lx, ly = 10, 438
s.rect(lx, ly, 390, 118, "#fafbfc", "#dbe3ec")
s.path(f"M{lx+12},{ly+18} H{lx+52}"); s.text(lx+60, ly+21, "relasi disimpan (ABox OWL / Neo4j)", 8.6, anchor="start")
s.path(f"M{lx+12},{ly+38} H{lx+52}", color=OR, dashed=True, marker="arrow_or")
s.text(lx+60, ly+41, "keluaran rule engine Prolog, tidak disimpan", 8.6, anchor="start")
s.add(f'<path d="M{lx+12},{ly+58} H{lx+50}" fill="none" stroke="{GREEN}" stroke-width="1.2" marker-end="url(#tri)"/>')
s.text(lx+60, ly+61, "subclass", 8.6, anchor="start")
s.text(lx+12, ly+82, "involvesRequirement ⊒ hasRequirement, dan hasRequirement ∘ hasAlternative", 8.3, anchor="start")
s.text(lx+12, ly+97, "(property chain).  * isEligibleFor | isNotEligibleFor | isUndecidedFor", 8.3, anchor="start")
s.text(lx+12, ly+111, "dideklarasikan saling disjoint (AllDisjointProperties).", 8.3, anchor="start")

open("ontology.svg", "w").write(s.render())
print("ok")
