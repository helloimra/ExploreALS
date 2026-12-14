"""v2.12.3 prospective portfolio overrides (zero diff on all frozen historical CSVs).

Synchronizes verified v2.12.3 follow-up findings across active portfolio cells:
- S06 (EALS-030 SARM1): dissects and narrows the Wingo cortical pQTL paradox without falsifying EALS-030
  (0/266 EUR coding/canonical-splice proxies falsified, GTEx v10 BA9 sole -1/+8 outlier, rs2239910
  Brain_Cortex MANE coding ENST00000585482 txQTL +0.5301 p=8.524e-14 vs rs35714695 non-coding retained-intron
  ENST00000585453, Snaptron-calibrated K641|E642 cryptic exon vs 6.2x-8.7x rival ALT_3SS_DEL_E642_3BP,
  cortical protein-vs-txQTL inversion and 17q11.2 pleiotropy open, and Watts 2024 flat SARM1 S548).
- C002 (EALS-002 STMN2): adds Watts 2024 thapsigargin ER-stress Day 1/Day 2 vs DMSO STMN2 S62
  phosphoproteomics (author protein-normalized -0.93 log2FC, +MAP4K4i null, opposing Tararuk 2006 JNK1
  MT-activity inhibition and Shin 2012 JNK degradation alongside unengaged JUN S63) and Vargas 2026 basal WT.
- C019 (EALS-019 Baricitinib / TYK2): corrects Konig 2026 to Cas9 CRISPRko, decouples Bye 2026 #2/107
  (2,500 nM = 657x NADALS CSF 3.804 nM) as unattributable high-dose polypharmacology (22 non-JAK diluted-lysate
  Kinobeads hits, non-kinase SEPTIN9 co-elution unseparated, GAK refuted at 4,862 nM, PDB 4W9X Sorrell 2016
  vs PDB 6VN8 Davis 2021 hinge parity, 14/16 assay ceiling + Table 9 IL6ST rival, EIF2AK1 downgraded),
  and logs loading-dose pilavapadin CNS AEs (NCT04455633/NCT04662281) vs non-loading NCT06203002 (0 posted results).
"""
from __future__ import annotations

V2123_PORTFOLIO_CELL_OVERRIDES: dict[str, dict[str, object]] = {
    "S06": {
        "key_quantitative_anchor_append": (
            " Comprehensive 17q11.2 pQTL dissection (RUN-P4-032) narrows Wingo's negative cortical SARM1 pQTL "
            "without falsifying EALS-030: 0/266 unique 1000G EUR proxies are coding/canonical-splice variants, "
            "GTEx v10 Brain_Frontal_Cortex_BA9 (NES=-0.2368, p=1.85e-5) is the sole negative significant tissue "
            "across 54 tissues (+8/-1), Open Targets v4 rs2239910 Brain_Cortex coding MANE ENST00000585482 txQTL "
            "is positive for ALS risk C (beta=+0.5301, p=8.524e-14) versus protective A increasing non-coding "
            "retained-intron ENST00000585453 (+0.6203), Snaptron calibrates the rs35714695 K641|E642 60-bp "
            "cryptic exon at 0.0180-0.0254% bulk ratio (58 upstream / 65 downstream GTEx samples; 6.2x-8.7x below "
            "rival E642-deleting alt-3'SS chr17:28388540-28395907(+); PMID:28334607; PMID:31439792), cortical "
            "protein-vs-MANE-txQTL sign inversion and 17q11.2 pleiotropy (POLDIP2/TMEM199/SLC46A1) remain open, "
            "and Watts 2023 (PMID:38314348) detects flat SARM1 S548 (+0.045, q=0.828; PMID:30333228) in human "
            "ALS iPSC-MNs."
        ),
    },
    "C002": {
        "key_quantitative_anchor_append": (
            " Human ALS iPSC-MN phosphoproteomics (Watts 2023 PMID:38314348) detects a thapsigargin ER-stress "
            "Day 1/Day 2 vs DMSO STMN2 S62 drop (author protein-normalized -0.93 log2FC, Perseus SAM s0>0 "
            "q=0.0332/0.0472, failing author significance gate; total STMN2 -0.35/-0.12; +MAP4K4i null q=1.0) "
            "opposing canonical JNK1 S62/S73 inhibition of SCG10 microtubule-depolymerizing activity (Tararuk "
            "2006 PMID:16618812) and JNK-driven SCG10 degradation (Shin 2012 PMID:23188802) alongside unengaged "
            "JUN S63 (-0.12/-0.15), while Vargas 2026 (PMID:41980068) confirms basal WT human i3 LMN STMN2 "
            "S50/S62 observability."
        ),
    },
    "C019": {
        "key_quantitative_anchor_replacements": [
            (
                "Konig 2026 CRISPRi [PMID:41832177, PXD043641",
                "Konig 2026 Cas9 CRISPRko [PMID:41832177, PXD043641",
            ),
        ],
        "key_quantitative_anchor_append": (
            " High-dose polypharmacology deconvolution (RUN-P4-032) formally decouples Bye 2026 #2/107 "
            "(2,500 nM Baricitinib = 657x NADALS CSF 3.804 nM) from EALS-019 Arm B as unattributable high-dose "
            "polypharmacology: ChEMBL/Klaeger 2017 (PMID:29191878; Stebbing 2020 PMID:32473600 hNAK affinities) "
            "identifies 27 biochemical/lysate-competition hits including 22 non-JAK diluted-lysate Kinobeads "
            "hits <=2,500 nM (AAK1 46 nM, non-kinase SEPTIN9 84 nM [lysate co-elution unseparated], MARK3/PKN1 "
            "104 nM, MARK2 125 nM, BMP2K 216 nM, EIF2AK1 335 nM; intact-cell 1-5 mM ATP IC50 unmeasured), GAK is "
            "refuted as driver at 4,862 nM (catalytic GAK mitophagy/autophagy roles PMID:34468012, PMID:34671015 "
            "vs kinase-independent C-terminal KO rescue PMID:42149668), PDB 4W9X (BMP2K+3JW; Sorrell 2016 "
            "PMID:26853940) matches PDB 6VN8 (JAK2+3JW; Davis 2021 PMID:33570945) hinge binding, Bye 2026 Stage "
            "5 withdraws CNTF/IGF-1/BDNF yet elevates Table 9 IL6ST (+0.2914, adj. p=0.0213) while 14/16 donors "
            "hit assay ceiling (0/106 partial q<0.10; leave-two-out ceiling-degenerate), EIF2AK1 is downgraded "
            "(Konig #18,262; Tian -AO CRISPRi null; PMID:38340717 vs PMID:40344059), loading-dose pilavapadin "
            "(LX9211) raises CNS AE withdrawals in NCT04455633 (16.0% at 100/10 mg, 26.4% at 200/20 mg vs 3.7% "
            "placebo; dizziness 15.1%/27.4% vs 1.9%) and NCT04662281 (34.2% vs 9.8% at 200/20 mg) whereas "
            "non-loading Phase 2b NCT06203002 has 0 posted CT.gov results as of Dec 2026, AAK1 substrate AP2M1 "
            "causes human DEE (PMID:31104773), and protective IFN-gamma/STAT1-3 vincristine axon survival "
            "(Murata 2023 PMID:37187216) adds a JAK1/STAT1-3 inhibition risk."
        ),
    },
}
