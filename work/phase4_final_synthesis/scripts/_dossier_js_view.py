"""Client-side Candidate Dossier & Monograph Standard v3.1 view (5Rs + Open Targets + FAIR / 4-Level Evidence Design Standard)."""
from __future__ import annotations

DOSSIER_JS_VIEW = """
const MONOGRAPH_ORDER = ['EALS-001','EALS-002','EALS-006','EALS-030','EALS-031','EALS-007','EALS-034','EALS-037'];
function dossierTierBand(t){
  if(t==='TIER_1_ACTIONABLE_NOW') return 'T1 Lead';
  if(t==='TIER_2_FOCUSED_GATE_FIRST') return 'T2 Validation';
  if(t==='TIER_3_EXPLORATORY_DISCOVERY') return 'T3 Discovery';
  if(t==='TIER_4_PARKED_INSUFFICIENT_EVIDENCE') return 'T4 Parked';
  if(t==='COMPANION_PROTOCOL_ONLY') return 'PD Protocol';
  if(t==='BIOMARKER_BENCHMARK_ONLY') return 'Biomarker/SOC';
  return 'Excluded';
}
function isDossierTopTier(t){ return t==='TIER_1_ACTIONABLE_NOW' || t==='TIER_2_FOCUSED_GATE_FIRST'; }
let dossierId = 'EALS-001';
let dossierSlice = 'ALL';
let dossierLens = 'ALL';

function trackLabel(t){
  if(t === 'A') return 'Clinical Drug / Regimen';
  if(t === 'B') return 'Molecular / Genetic Target';
  if(t === 'BIOMARKER') return 'Fluid Staging Biomarker';
  return 'Candidate Modality';
}

const WHITESPACE_META = {
  OPEN_WHITESPACE: {
    short: 'Open',
    label: 'Open Whitespace',
    tbl: 'Open Whitespace',
    cls: 'text-[var(--success)] border-[var(--success)]',
    tip: '0 clinical trials on target in any disease and 0 disclosed patent or preclinical drug preemption'
  },
  PRECLINICAL_IP_OR_NON_ALS_PRECEDENT: {
    short: 'Non-ALS / IP',
    label: 'Preclinical IP / Non-ALS',
    tbl: 'Non-ALS / IP',
    cls: 'text-[var(--primary)] border-[var(--primary)]',
    tip: '0 ALS clinical trials on target, with disclosed preclinical patent/ASO prior art or non-ALS clinical precedent'
  },
  NEW_MODALITY_ON_CLINICAL_TARGET: {
    short: 'New Mod',
    label: 'New Modality',
    tbl: 'New Modality',
    cls: 'text-[var(--warning)] border-[var(--warning)]',
    tip: 'Clinical activity exists on target in another modality or route, with 0 clinical trials in this modality'
  },
  ACTIVE_CLINICAL_OR_REPURPOSED: {
    short: 'Clinical',
    label: 'Clinical Active',
    tbl: 'Clinical Active',
    cls: 'text-[var(--muted-foreground)] border-[var(--border)]',
    tip: 'Active or prior human ALS clinical trials on the same target and modality, or clinical repurposing'
  }
};
function shortWhitespace(ws){ return (WHITESPACE_META[ws] && WHITESPACE_META[ws].short) || ''; }
function whitespaceBadge(ws, compact=false){
  const m = WHITESPACE_META[ws];
  if(!m) return '';
  const txt = compact ? (m.tbl || m.label) : m.label;
  return `<span class="inline-block px-1.5 py-0.5 rounded font-mono font-semibold border ${m.cls} text-xs whitespace-nowrap" title="${esc(m.tip)}">${esc(txt)}</span>`;
}

const ENUM_LABELS = {
  TIER_1_ACTIONABLE_NOW: 'Tier 1 · Translational Lead',
  TIER_2_FOCUSED_GATE_FIRST: 'Tier 2 · Validation Gate',
  TIER_3_EXPLORATORY_DISCOVERY: 'Tier 3 · Exploratory Discovery',
  TIER_4_PARKED_INSUFFICIENT_EVIDENCE: 'Tier 4 · Parked Watchlist (Insufficient Evidence)',
  COMPANION_PROTOCOL_ONLY: 'Clinical PD Protocol',
  BIOMARKER_BENCHMARK_ONLY: 'Biomarker / SOC Benchmark',
  DROPPED_FALSIFIED_EXCLUDED: 'Drop · Excluded Regimens',
  PASS_CLEAN_GE2MM: 'Pass · Clean (>=2 Mismatches)',
  CAUTION_1MM_OR_WOBBLE_NONCONSTRAINED: 'Caution · Non-Constrained 1-mm / Wobble / 25bp 2-mm',
  WARN_1MM_OR_WOBBLE_CONSTRAINED_NEURONAL: 'Warn · Constrained CNS 1-mm / Bulge',
  FAIL_EXACT_0MM_OFFTARGET: 'Fail · Exact 0-mm Off-Target',
  TRL_6_PH2B_SUBGROUP_BIOLOGIC: 'Phase 2b Subgroup Biologic',
  TRL_5_HUMAN_ALS_PK_PD_PROVEN: 'Human ALS PK/PD Proven',
  TRL_4_ACTIVE_PH1_CLASS_OR_NCE: 'Active Phase 1 / NCE Class',
  TRL_3_PRECLINICAL_SSO_COORDINATE: 'Preclinical GRCh38 SSO',
  TRL_2_PRECLINICAL_MODALITY_DISCOVERY: 'Preclinical Modality',
  TRL_1_TARGET_TOOL_PROBE_WATCHLIST: 'Target Watchlist / Tool Probe',
  PROTOCOL_COMPANION_NA: 'Biomarker / PD Reference (N/A)',
  MEASURED_HUMAN_GENETICS_AND_PATHOLOGY: 'Human Genetics + CNS Pathology',
  MEASURED_HUMAN_RCT_OR_CLINICAL_TRIAL: 'Human ALS Clinical Trial / RCT',
  MEASURED_HUMAN_TDP43_PATHOLOGY_AND_RESCUE: 'Human TDP-43 Pathology + Rescue',
  MEASURED_HUMAN_RCT_SUBGROUP: 'Human ALS RCT Subgroup',
  MEASURED_C9FTD_FRACTION_PROTEOMICS: 'Human C9-FTD Fraction Proteomics',
  MEASURED_HUMAN_SPATIAL_OR_SNRNA: 'Human Spatial / snRNA-seq',
  MEASURED_HUMAN_CSF_PROTEOMICS: 'Antemortem Human CSF Proteomics',
  MEASURED_HUMAN_POSTMORTEM_SPLICING_AND_IN_VITRO_PROTEIN: 'Human Postmortem Splicing + In Vitro Protein',
  MEASURED_HUMAN_PK_AND_SAFETY: 'Human PK / Regulatory Safety',
  MEASURED_HUMAN_PK_AND_IPSC_SCREEN: 'Human PK / Patient iPSC-MN Screen',
  MEASURED_HUMAN_BULK_RNA_AND_PRECLINICAL_RESCUE: 'Human Bulk CNS RNA + Preclinical Rescue',
  MEASURED_HUMAN_BULK_RNA_AND_IN_VITRO_SPLICING: 'Human Bulk Tissue RNA + In Vitro Splicing',
  PROTOCOL_STAGE_GATING_ONLY: 'Clinical Stage-Gating Protocol',
  TARGETED_PRECLINICAL_VALIDATION_GATE: 'Preclinical Cellular / Tissue Validation',
  TRANSLATIONAL_BIOMARKER_OR_PH1B_PKPD_GATE: 'Human Biofluid / Phase 1b PK-PD Study',
  DE_NOVO_CHEMICAL_OR_BIOLOGIC_DISCOVERY_GATE: 'Chemical / Biologic Modality Discovery',
  BIOMARKER_ENRICHED_PHASE3_EFFICACY_TRIAL: 'Biomarker-Enriched Phase 3 Survival RCT',
  CLINICAL_PROTOCOL_STANDARDIZATION: 'Clinical Protocol / Calibration Standard',
  NOT_APPLICABLE_FALSIFIED: 'N/A: Deprioritized (Negative Clinical or PK Evidence)',
  GENETICS_MENDELIAN_GWAS: 'Human ALS Genetics: Mendelian & GWAS',
  TDP43_SPLICING_APA: 'TDP-43 Cryptic Splicing & Polyadenylation',
  CNS_TISSUE_OMICS: 'Human CNS Spatial, snRNA & Subcellular Omics',
  CSF_AND_PHYSIOLOGY: 'Antemortem CSF Proteomics & Physiology',
  CLINICAL_TRIALS_SUBGROUPS: 'Human ALS Clinical Trials & Subgroups',
  IPSC_PHENOTYPIC_SCREEN: 'Patient iPSC-MN Phenotypic Screen',
  CRYPTIC_EXON_SKIP: 'Cryptic Cassette Exon Skipping',
  CRYPTIC_ALE_PAS_BLOCK: "Cryptic 3'SS / Premature PolyA Blockade",
  CONSTITUTIVE_EXON_INCLUSION: 'Constitutive Exon Inclusion Rescue',
  DISTAL_3UTR_EXTENSION: "Distal 3'-UTR Extension Suppression",
  SUPPORTED: 'Supported (Human Genetics + Pathology)',
  UNPROVEN_UNTESTED: 'Untested / Unresolved (Validation Required)',
  ESTABLISHED_BENCHMARK: 'Established Clinical / PD Benchmark',
  CANDIDATE_BIOMARKER: 'Candidate Biomarker (Pre-Validation)',
  FALSIFIED_CLINICAL: 'Excluded · Human ALS RCT Futility',
  FALSIFIED_PK_SAFETY: 'Excluded · CNS Exposure / Safety Limit',
  DEPRIORITIZED_TESTED_REGIMEN: 'Deprioritized · Tested Regimen',
  ARTIFACT_CONFOUNDED: 'Excluded · Assay Confounding',
  KEEP_CORE: 'Keep · Core',
  KEEP_EXPLORATORY_UNPROVEN: 'Keep · Exploratory',
  RECLASSIFY_BENCHMARK_OR_BIOMARKER: 'Benchmark / Biomarker',
  DROP: 'Drop · Excluded',
  OPEN_WHITESPACE: 'Open Whitespace',
  PRECLINICAL_IP_OR_NON_ALS_PRECEDENT: 'Preclinical IP / Non-ALS Precedent',
  NEW_MODALITY_ON_CLINICAL_TARGET: 'New Modality on Clinical Target',
  ACTIVE_CLINICAL_OR_REPURPOSED: 'Clinical Active / Repurposed',
  NON_THERAPEUTIC_OR_EXCLUDED: 'Benchmarks & Excluded',
  SKIP_CRYPTIC_EXON: "Steric 2'-MOE SSO · Cryptic Exon Skip",
  CRYPTIC_EXON2A_3SS_PAS_BLOCK: "Steric 2'-MOE SSO · Proximal Exon-2a (+8..+25) Coupled 3'SS & Premature PolyA Blockade",
  CRYPTIC_CASSETTE_EXON_SKIP: "Steric 2'-MOE SSO · Cryptic Cassette Skip",
  CRYPTIC_CASSETTE_MAJOR_3SS_AND_SHARED_EXON: "Steric 2'-MOE SSO · Major 3'SS + Exonic",
  CRYPTIC_CASSETTE_DOWNSTREAM_INTRONIC_ISE: "Steric 2'-MOE SSO · Downstream Intronic ISE",
  INCLUDE_CONSTITUTIVE_EXON: "Steric 2'-MOE SSO · Putative Intron-5 Site (ISS vs ISE Check)",
  INCLUDE_INTRON9_ISS_COMPETITION: "Steric 2'-MOE SSO · Intron-9 ISS/IPA Competition",
  INCLUDE_EXON_UPSTREAM_UG: "Steric 2'-MOE SSO · Exon-5 Inclusion (UG)",
  CRYPTIC_ALE_3SS_ACCEPTOR_BLOCK: "Steric 2'-MOE SSO · Cryptic ALE 3'SS Block",
  CRYPTIC_A3SS_PROXIMAL_EXON_BLOCK: "Steric 2'-MOE SSO · Cryptic A3SS Exonic Block (+8..+27)",
  CRYPTIC_A3SS_ACCEPTOR_BLOCK: "Steric 2'-MOE SSO · Cryptic A3SS Acceptor Block",
  DISTAL_3UTR_EXT_PAS_WINDOW: "Distal 3'-UTR Extension Window (Steric Distal-PAS SSO or 3'-Ext siRNA)",
  CRYPTIC_3EXT_ISOFORM_GAPMER_WINDOW: "Exploratory 3'-Ext RNase-H Gapmer ASO Window (vs. Steric PAS / 3'-Ext siRNA Check)",
  MULTIPLEX_CORE: 'Multiplex Core',
  SINGLE_LOCUS_LEAD: 'Single-Locus Lead',
  EXPLORATORY_LOCUS: 'Exploratory Locus',
  EXCLUDED_ALU_REPEAT: 'Excluded (Alu Repeat)',
  NONE_FALSIFIED_CLINICAL: 'None: Deprioritized following negative human ALS clinical trial outcomes.',
  NONE_FALSIFIED_PK_SAFETY: 'None: Deprioritized due to inadequate unbound human CNS exposure or dose-limiting toxicity.',
  NONE_DEPRIORITIZED_TESTED_REGIMEN: 'None: Tested regimen deprioritized based on negative biomarker, combination, or sensitivity outcomes and exposure margins (distinct from target falsification).',
  NONE_ARTIFACT_CONFOUNDED: 'None: Assay perturbation sits within basal media noise and opposes human genetic directionality.',
};
const HURDLE_TOK = {
  SSO:'SSO', ASO:'ASO', IT:'IT', IV:'IV', SC:'SC', GLP:'GLP', CSF:'CSF', CNS:'CNS', BBB:'BBB', PD:'PD', PK:'PK',
  MN:'MN', CE:'CE', ALS:'ALS', FTD:'FTD', RCT:'RCT', MWC:'MWC', PAS:'PAS', ALE:'ALE', CLIA:'CLIA', RT:'RT',
  NCE:'NCE', TPM:'TPM', GWAS:'GWAS', OMIM:'OMIM', LOEUF:'LOEUF', STMN2:'STMN2', UNC13A:'UNC13A', KCNQ2:'KCNQ2',
  SARM1:'SARM1', BA4:'BA4', BA9:'BA9', C5:'C5', STAT2:'STAT2', STAT3:'STAT3', NADPH:'NADPH', GSH:'GSH', PPP:'PPP',
  ATP:'ATP', ROS:'ROS', DIA:'DIA', MS:'MS', TMT:'TMT', DNAJB2:'DNAJB2', DNAJB2A:'DNAJB2a', DNAJB2B:'DNAJB2b',
  IREB2:'IREB2', TFRC:'TFRC', HDGFL2:'HDGFL2', CASM:'CASM', ECM:'ECM', C1Q:'C1q', C1QA:'C1QA', '3KYQ':'3KYQ',
  '6VCD':'6VCD', FBXL5:'FBXL5', IRP2:'IRP2', '2Z0D':'2Z0D', TMS:'TMS', SICI:'SICI', SDTC:'SDTC', NPTX2:'NPTX2',
  CXCL10:'CXCL10', PE:'PE', DVT:'DVT', NADALS:'NADALS', FAIR:'FAIR-ALS', II:'II', PROTAC:'PROTAC', SATB2:'SATB2',
  LEMD2:'LEMD2', ANXA11:'ANXA11', SUN1:'SUN1', CHMP7:'CHMP7', NEFH:'NEFH', BSN:'BSN', APP:'APP',
  SOD1:'SOD1', G93A:'G93A', KO:'KO', WT:'WT', SCFD1:'SCFD1', G2E3:'G2E3', YKT6:'YKT6', CYS195:'Cys195', Y64C:'Y64C',
  ALU:'Alu', EQTL:'eQTL', INTRON1:'Intron-1', '0MM':'0-mm', CRISPRI:'CRISPRi', CRISPRA:'CRISPRa',
  PFKM:'PFKM', PFKL:'PFKL', SRF:'SRF', IFN:'IFN', ISGS:'ISGs', UG8:'UG8', CADPR:'cADPR', NFL:'NfL', PNFH:'pNfH',
  KPUU:'Kp,uu', IPSC:'iPSC', TLOCK:'T-Lock', GOF:'GoF', LOF:'LoF', TDP43:'TDP-43', TSTMN2:'tSTMN2', SST2:'sST2',
  PSTAT:'pSTAT', PSTAT2:'pSTAT2', PSTAT3:'pSTAT3', DISIRNA:'di-siRNA', QPCR:'qPCR', DDPCR:'ddPCR', PH1B:'Ph1b',
  PH3:'Ph3', CA2:'Ca2+', '2FE2S':'[2Fe-2S]', QRL201:'QRL-201', TPN101:'TPN-101', ORF1P:'ORF1p', '3SS':"3'SS",
  '5SS':"5'SS", C5AR1:'C5aR1', CTAIL:'C-tail', LT1PCT:'<1%', '34PCT':'34%', '36PCT':'36%',
  '1P5TPM':'1.04 TPM (GTEx v10; 1.50 v8)', '2P5UM':'2.5 uM', '400UM':'400 uM', '4NM':'4 nM', '2500NM':'2,500 nM', PGML:'pg/mL',
  '1PLEX':'1-plex', '2PLEX':'2-plex', '3PLEX':'3-plex', PLI1:'pLI=1.0', '14Q12':'14q12', N6:'n=6', N7:'n=7', P80:'p80',
  ELLA:'Ella', EUROIMMUN:'Euroimmun', GFAP:'GFAP', ER:'ER', EV:'EV', NHP:'NHP', EC50:'EC50', MRNA:'mRNA',
  SNRNA:'snRNA', C9:'C9', SALS:'sALS', C9FTD:'C9-FTD', BYE2025:'Bye 2025', JAK1:'JAK1', JAK2:'JAK2',
  APA:'APA', CATCH22:'trade-off', ISE:'ISE', ISS:'ISS', BIP:'BiP', CHOP:'CHOP', ERAD:'ERAD', PRM:'PRM',
  CGAS:'cGAS', STING:'STING', STING1:'STING1', IFI16:'IFI16', '23CGAMP':"2'3'-cGAMP", '6MJW':'6MJW',
  SER434:'Ser434', TYR248:'Tyr248', ASN482:'Asn482', HSV1:'HSV-1', C9NEG:'C9-neg', L1HS:'L1HS', IL6:'IL-6', '1151BP':'1,151-bp', N25:'n>=25', N20:'n>=20',
  '48MG':'48 mg', VTE:'VTE', AAK1:'AAK1', AA:'A/A', ANQUR:'ANQUR', FVC:'FVC', GE80:'>=80%', SIMOA:'Simoa',
  '2OMOE':"2'-MOE", POLII:'Pol II', ELK1:'ELK1', FDR:'FDR', MW:'MW', WASHU:'WashU', MWU:'MWU',
  BIOVENDOR:'BioVendor', ELISA:'ELISA', NDEV:'NDEV', DPCR:'dPCR', LOQ:'LOQ', SCG10:'SCG10', N9:'N=9',
  '1PE':'1 PE', '1DVT':'1 DVT', NCT04082832:'NCT04082832', NCT04313166:'NCT04313166', OLE:'OLE',
  PTDP43:'pTDP-43', '144MG':'144 mg', '53NM':'53 nM', MNS:'MNs', MTD:'MTD', PET:'PET', CUATSM:'CuATSM',
  ICH:'ICH', M3R2:'M3(R2)', FCRN:'FcRn', CD38:'CD38', IMGL:'iMGL', CONQUR:'CONQUR',
  IL33:'IL-33', CTRL:'control', EXON5:'Exon-5', INTRON5:'Intron-5', POPS:'PO/PS',
  EXON2A:'Exon-2a', INTRON8:'Intron-8', INTRON4:'Intron-4',
  IPA:'IPA', '3UTR':"3'-UTR", '952BP':'952-bp', N3:'n=3', HEALEY:'HEALEY', N42:'N=42', N55:'N=55',
  QD:'QD', BID:'BID', DPR:'DPR', ALSTDP:'ALS-TDP', RMT:'RMT', EP09C:'EP09c', CLSI:'CLSI', TT:'TT',
  '3V5Z':'3V5Z', '6C1R':'6C1R', SITE2:'Site-2', NCT03293069:'NCT03293069', NCT04993755:'NCT04993755',
  ACTRN12622000927729:'ACTRN12622000927729', PMX205:'PMX 205', RS138273846:'rs138273846',
  MS2:'MS2', TMTPRO:'TMTpro', PSER3:'pSer3', CFL1:'CFL1', DPP6:'DPP6', DPP10:'DPP10',
  RBC:'RBC', WBC:'WBC', LP:'LP', QC:'QC', RS3831317:'rs3831317', AD:'AD',
  SPHINGOLIPID:'sphingolipid', SCREENING:'screening', SAFEGUARD:'safeguard', SPTLC1:'SPTLC1', SPTLC2:'SPTLC2',
  INTRON15:'Intron-15', INEURON:'iNeuron', NAMPT:'NAMPT', NMNAT2:'NMNAT2', NMN:'NMN', NAD:'NAD+', NMD:'NMD',
  CYFIP1:'CYFIP1', CYFIP2:'CYFIP2', DEE65:'DEE65', WRC:'WRC', NADSYN1:'NADSYN1', LONGREAD:'long-read',
  CYS311ALA:'Cys311Ala', NONCOVALENT:'non-covalent', TREG:'Treg', TSDR:'TSDR', CD56BRIGHT:'CD56bright',
  NK:'NK', SCD25:'sCD25', TRICULTURE:'tri-culture', NEUROVASCULAR:'neurovascular', MICROGLIAL:'microglial',
  TE:'TE', EC80:'EC80', DRG:'DRG', MUNE:'MUNE', CMAP:'CMAP', LC3YLATION:'LC3ylation', OFFTARGET:'off-target',
  OFFTARGETS:'off-targets', ARM:'ARM', INTRON9:'Intron-9', A3SS:'A3SS', '1OF10':'1/10', EDINBURGH:'Edinburgh',
  TDP:'TDP', PH2:'Ph2', CBOUTON:'C-bouton', RNP:'RNP', POLYA:'polyA', GOLGI:'Golgi', SNARE:'SNARE',
  RNA:'RNA', VRG50635:'VRG50635', '600MG':'600 mg', '1DEOXYSPL':'1-deoxysphingolipid', A:'A', B:'B', TYK2:'TYK2',
  WINDOW5:'Window #5', ASO13:'ASO 13', PV:'PV+', '3RACE':"3'-RACE",
  JDOMAIN:'J-domain', HSP70:'Hsp70', ATPASE:'ATPase', AAV:'AAV', '1485BP':'1,485-bp', CDS:'CDS',
  V58L:'p.V58L', E425K:'p.E425K', FBXO3:'FBXO3', NEK1:'NEK1', NYGC:'NYGC',
  CFAP410:'CFAP410', C21ORF2:'C21orf2', DNAJC7:'DNAJC7', TPR:'TPR', LRR:'LRR',
  TARDBP:'TARDBP', KD:'KD', VCAM1:'VCAM1+', TBK1:'TBK1', IRF3:'IRF3', IFNI:'IFN-I', IFNAR:'IFNAR',
  SSAAV:'ssAAV', '2187BP':'2,187-bp', EALS019:'EALS-019', EALS053:'EALS-053',
  '25MG':'25 mg', NCT05508074:'NCT05508074', PPP1R15A:'PPP1R15A', ITT:'ITT', ALSFRSR:'ALSFRS-R', CMAX:'Cmax',
  EXON1:'Exon-1', BK:'BK', PNKD3:'PNKD3', KCNMA1:'KCNMA1', KCNMB4:'KCNMB4', BETA4:'beta4',
  WO2023104693:'WO2023104693', ACTL6A:'ACTL6A', ACTL6B:'ACTL6B', INSR:'INSR', IGF1R:'IGF1R',
  WO2023237638A1:'WO2023237638A1', U7:'U7', FTO:'FTO', UCL:'UCL', INSRB:'INSR-B',
  '23AA':'+23-aa', '9X':'9.2x',
  COLOC:'coloc', SUSIE:'SuSiE', TMEM175:'TMEM175', DGKQ:'DGKQ', '105BP':'105-bp', LYPAP:'LyPAP', PH:'pH',
  GWS:'GWS', FINNGEN:'FinnGen', GAK:'GAK', IDUA:'IDUA', KPLUS:'K+', HPLUS:'H+',
};
function humanizeEnum(s){
  if(!s || s === 'NONE') return 'None';
  if(ENUM_LABELS[s]) return ENUM_LABELS[s];
  return String(s).replace(/_/g, ' ');
}
function formatHurdle(code){
  if(!code || code === 'NONE') return 'None';
  const pre = String(code)
    .replace(/SPONSOR_OWNED_ICH_M3R2_SINGLE_ENTITY_GLP_TOX_AND_NHP_CERVICAL_BA4_BIODISTRIBUTION_INDEPENDENT_SINGLE_ENTITY_TOX/g, 'Single-agent_ICH_M3R2_GLP_IT_toxicology_and_NHP_cervical_BA4_biodistribution')
    .replace(/PROVISIONAL_POSSIBLE_OPPOSITE_SIGN/g, 'Opposite-direction')
    .replace(/OPPOSITE_SIGN/g, 'opposite-direction')
    .replace(/SPONSOR_OWNED_/g, 'Single-agent_')
    .replace(/FACTORIAL_CONTRIBUTION/g, 'factorial contribution')
    .replace(/ICH_M3R2/g, 'ICH M3(R2)')
    .replace(/INDEPENDENT_SINGLE_ENTITY_TOX/g, 'standalone single-agent tox qualification')
    .replace(/6_TO_9MG/g, '6–9 mg')
    .replace(/2_4MG/g, '2–4 mg')
    .replace(/LE_3MG_STRAND/g, '<=3 mg/strand')
    .replace(/LE_3MG/g, '<=3 mg')
    .replace(/EXON1_6/g, 'Exon 1-6')
    .replace(/LE_5_5PCT/g, '<=5.5%')
    .replace(/24_TO_48MG/g, '24–48 mg')
    .replace(/PH2_3/g, 'Ph2/3')
    .replace(/PH1A_1B/g, 'Ph1a/1b')
    .replace(/6VS6/g, '6 vs 6')
    .replace(/5VS4/g, '5 vs 4')
    .replace(/1VS2/g, '1 vs 2')
    .replace(/FE_O_FE/g, '[Fe-O-Fe]')
    .replace(/TPN101_TP/g, 'TPN-101-TP')
    .replace(/FAIR_ALS_II/g, 'FAIR-ALS II')
    .replace(/FAIRPARK_II/g, 'FAIRPARK-II')
    .replace(/PMID_37317638/g, 'PMID:37317638')
    .replace(/KP_UU/g, 'KPUU')
    .replace(/GT99_9PCT/g, '>99.9%')
    .replace(/LT0_1PCT/g, '<0.1%')
    .replace(/PLUS0048/g, '+0.048')
    .replace(/8_7PCT/g, '8.7%')
    .replace(/LE_3700/g, '<=3,700')
    .replace(/PLI_0_996/g, 'pLI=0.996')
    .replace(/CHRONOS_MINUS1_54/g, 'Chronos=-1.54')
    .replace(/CHRONOS_MINUS1_26/g, 'Chronos=-1.26')
    .replace(/NON_ORTHOSTERIC/g, 'non-orthosteric')
    .replace(/NON_C9/g, 'non-C9')
    .replace(/NON_TDP(?:43)?(?=_|$)/g, 'non-TDP-43')
    .replace(/BASELINE_34PCT/g, 'baseline_(34%)')
    .replace(/COUNTER_SCREEN/g, 'counter-screen')
    .replace(/PRE_PH3/g, 'Pre-Ph3')
    .replace(/POST_QRL201/g, 'Post-QRL-201')
    .replace(/ALS_GLIA/g, 'ALS-Glia')
    .replace(/AA324_328/g, 'aa 324-328 SKECF')
    .replace(/Q48_TO_Q72H/g, 'q48h-q72h')
    .replace(/NAMPT_NMNAT2/g, 'NAMPT->NMNAT2')
    .replace(/NMN_NAD/g, 'NMN/NAD+')
    .replace(/NMD_BLOCKED/g, 'NMD-blocked')
    .replace(/NEURON_RESTRICTED/g, 'Neuron-restricted')
    .replace(/IFNAR_INDEPENDENT/g, 'IFNAR-independent')
    .replace(/EALS019_EALS053/g, 'EALS-019 / EALS-053')
    .replace(/CHR4P16_3/g, 'chr4p16.3')
    .replace(/SUB_GWS/g, 'sub-GWS')
    .replace(/GAK_IDUA/g, 'GAK/IDUA')
    .replace(/POSTMORTEM_UNCONFIRMED/g, 'Postmortem-unconfirmed')
    .replace(/KPLUS_VS_HPLUS/g, 'K+-vs-H+')
    .replace(/H_LEAK/g, 'H+-leak');
  const words = pre.split('_').filter(Boolean).map(w => {
    if(HURDLE_TOK[w]) return HURDLE_TOK[w];
    if(/^(#|<=|>=|<|>|\\(|-0\\.|[0-9]|EALS-|pLI=|Chronos=|factorial|ICH|independent|Pre-|Post-|ALS-|non-|counter-|aa |Exon |\\[Fe|NAMPT->|NMN\\/|NMD-|Neuron-|IFNAR-|Ph2\\/|Ph1a\\/|TPN-|FAIR|PMID:|chr4p16|sub-GWS|GAK\\/|Postmortem-|K\\+-vs-H\\+|H\\+-leak)/.test(w)) return w;
    if(/^RS[0-9]+$/.test(w)) return w.toLowerCase();
    return w.toLowerCase();
  });
  const out = words.join(' ');
  return out ? (/^(?:iPSC|iMGL|iNeuron|sST2|sCD25|pNfH|pSTAT|pLI=|pSer3|p\\.[A-Z]|cADPR|cGAS|mRNA|snRNA|tSTMN2|q48h|n>=|ssAAV|scAAV|rs[0-9]+|chr[0-9XY]+)/.test(out) ? out : (out[0].toUpperCase() + out.slice(1))) : code;
}
function formatPrior(code){
  if(!code || code === 'NONE') return 'Empirical data (no quantitative PK-PD or biophysical model)';
  return String(code)
    .replace(/^COARSE_PRIOR_ONLY:/, '')
    .replace(/Pgp_BCRP_effluxed_Kpuu_le_1_unbound_human_CNS_peak_15_to_30nM_from_NDA020599_Cu_plasma_22\\.2_to_29\\.6nM/g, 'P-gp/BCRP-effluxed Kp,uu <= 1.0 unbound human CNS peak (~15–30 nM, <=50 nM) from NDA 020599 estimated Cu,plasma (22.2–29.6 nM)')
    .replace(/Modeled_Kpuu_0\\.65_on_FDA_fup_0\\.05_to_0\\.11/g, 'Modeled Kp,uu ~ 0.65 on FDA fu,p = 0.05–0.11 (~120–280 nM Cu,brain vs 20–40 uM ISR)')
    .replace(/OAT3_MRP4_efflux_Kpuu_lt_0\\.05_on_NDA016273_fup/g, 'OAT3/MRP4 anionic BBB efflux (Kp,uu < 0.05) on NDA 016273 fu,p (~1–5 nM Cu,CNS)')
    .replace(/Modeled_fup_and_Kpuu_beyond_measured_35\\.2_to_61\\.0nM_total_plasma_Cmax/g, 'Modeled fu,p & Kp,uu (~5–20 nM Cu,brain) beyond measured 35.2–61.0 nM total plasma Cmax')
    .replace(/Anionic_MPA_efflux_Kpuu_on_NDA050722_fup_0\\.03/g, 'OAT3/MRP anionic MPA efflux Kp,uu on NDA 050722 fu,p = 0.03 (~15–55 nM Cu,brain)')
    .replace(/Passive_Kpuu_le_1_and_CAD_lysosomal_partitioning_on_NDA021807_fup/g, 'Passive Kp,uu <= 1.0 & CAD lipid partitioning on NDA 021807 fu,p (~3–15 nM combined free CNS)')
    .replace(/Pgp_attenuated_Kpuu_on_NDA213969_fup_le_0\\.01/g, 'P-gp-attenuated Kp,uu on NDA 213969 fu,p <= 0.01 (~2–13 nM Cu,brain)')
    .replace(/8mer_MWC_1x_parallel_Bliss_to_2_to_7x_epistatic_bounds/g, '8-mer MWC (1.0x parallel Bliss to ~2–7x NMNAT2-coupled bounds)')
    .replace(/1x_parallel_Bliss_to_2_to_7x_MWC_SARM1_bounds/g, '1.0x parallel Bliss to ~2–7x MWC SARM1 bounds')
    .replace(/Bifurcated_PKPD_ODE_79_to_30_to_0pct_coupled_PI3P_LRRK2_CASM/g, 'Bifurcated PK/PD ODE (~79% dead-zone -> ~30% matched -> 0% slow coupled +PI(3)P->LRRK2/CASM)')
    .replace(/Bifurcated_PKPD_ODE_79pct_osmotic_deadzone_vs_0pct_coupled_PI3P_LRRK2_CASM/g, 'Bifurcated PK/PD ODE (~79% osmotic dead-zone vs ~30%/0% coupled +PI(3)P->LRRK2/CASM)')
    .replace(/8mer_MWC_order_of_magnitude_2_to_7x/g, '8-mer MWC order-of-magnitude (~2–7x)')
    .replace(/Tm_dG37_AVI_2Z0D_contacts/g, 'SantaLucia Tm, ΔG37, AlphaGenome AVI & PDB 2Z0D contacts')
    .replace(/Tm_dG37_AVI_composite_score/g, 'SantaLucia Tm, ΔG37 & AlphaGenome AVI composite score')
    .replace(/79_to_30_to_0pct/g, '~79% -> ~30% -> 0%')
    .replace(/Operationalized_MIROCALS_p79_bridging_Schoenfeld_HR070_and_platform_offset_sensitivity/g, 'Operationalized MIROCALS ~79th-pct CLSI EP09c bridging, Schoenfeld HR = 0.70 & platform-offset sensitivity')
    .replace(/Matched_basis_unbound_CSF_JAK1_15_to_16pct_IL6_IL2_7_to_11pct_IFNa_and_CSF_p80_to_ALS_Glia_mapping/g, 'Matched-basis unbound CSF JAK1 occupancy (15–16% IL-6/IL-2, 7–11% primary IFN-alpha) & CSF p80-to-cortical ALS-Glia mapping')
    .replace(/30_to_40pct/g, '~30–40%')
    .replace(/45_to_50pct/g, '~45–50%')
    .replace(/Post_hoc/g, 'Post-hoc')
    .replace(/8_7pct/g, '8.7%')
    .replace(/35_to_50pct/g, '35–50%')
    .replace(/2_to_7x/g, '~2–7x')
    .replace(/minus85A3/g, '-85 Å³')
    .replace(/plus85A3/g, '+85 Å³')
    .replace(/tau_ge_72h/g, 'τ ≥ 72h')
    .replace(/3700pg/g, '3,700 pg/mL')
    .replace(/HR062/g, 'HR = 0.62')
    .replace(/HR070/g, 'HR = 0.70')
    .replace(/53nM/g, '53 nM')
    .replace(/ALS_Glia/g, 'ALS-Glia')
    .replace(/mixed_POPS/g, 'mixed PO/PS')
    .replace(/Intron5/g, 'Intron-5')
    .replace(/intron9/g, 'Intron-9')
    .replace(/3UTR/g, "3'-UTR")
    .replace(/retired_window3/g, 'excluded Window #3')
    .replace(/_/g, ' ');
}
function formatModality(s){
  if(!s) return '';
  const raw = String(s);
  const out = (!raw.includes('_') ? raw : raw
    .replace(/^Dropped_Failed_Human_ALS_Clinical_Regimen_/, 'Dropped (Failed Human ALS RCT): ')
    .replace(/^Dropped_PK_or_Safety_Infeasible_Regimen_/, 'Dropped (Infeasible Human CNS PK / Safety): ')
    .replace(/^Dropped_Confounded_Postmortem_Transcriptomic_Target_/, 'Dropped (Assay-Confounded Screen Hit): ')
    .replace(/2OMOE/g, "2'-O-MOE").replace(/POPS/g, 'PO/PS').replace(/TLock/g, 'T-Lock').replace(/72mg/g, '72 mg')
    .replace(/ARM_TIR/g, 'ARM-TIR').replace(/ASHA624/g, 'ASHA-624').replace(/NaV1_6/g, 'NaV1.6')
    .replace(/Kv7_2_7_3/g, 'Kv7.2/7.3').replace(/Half_Life_Extended/g, 'Half-Life-Extended')
    .replace(/ECM_Anchored/g, 'ECM-Anchored').replace(/Anti_C1q/g, 'Anti-C1q')
    .replace(/Allele_Specific/g, 'Allele-Specific').replace(/Neuron_Selective/g, 'Neuron-Selective')
    .replace(/Non_Covalent/g, 'Non-Covalent').replace(/Non_Orthosteric/g, 'Non-Orthosteric').replace(/Non_Chelating/g, 'Non-Chelating')
    .replace(/CTail_aa324_328/g, 'C-Tail (aa 324–328 SKECF)').replace(/Intron8/g, 'Intron-8').replace(/Intron9/g, 'Intron-9')
    .replace(/ERAD_Sparing/g, 'ERAD-Sparing')
    .replace(/Early_Onset_LE12m/g, 'Early-Onset (<=12m)').replace(/Q48_to_Q72h/g, 'q48h–q72h')
    .replace(/LINE1_RT/g, 'LINE-1 RT').replace(/TPN101/g, 'TPN-101').replace(/JAK2_Sparing/g, 'JAK2-Sparing')
    .replace(/ldIL2/g, 'ld-IL-2').replace(/CTLA4Ig/g, 'CTLA4-Ig').replace(/IL2/g, 'IL-2').replace(/ALSFRSR/g, 'ALSFRS-R').replace(/N137/g, 'N=137').replace(/24wk/g, '24-wk')
    .replace(/Brain_Penetrant/g, 'Brain-Penetrant').replace(/Low_Dose/g, 'Low-Dose')
    .replace(/Neuron_Restricted/g, 'Neuron-Restricted').replace(/Pre_Safety_Clearance/g, '(Pre-Safety-Clearance)')
    .replace(/Kplus_Selective/g, 'K+-Selective').replace(/Pre_Polarity_Gate/g, '(Pre-Polarity Gate)')
    .replace(/ssAAV_TBK1/g, 'ssAAV-TBK1')
    .replace(/NON_CARRIER/g, 'non-carrier')
    .replace(/_/g, ' '))
    .replace(/\\b1485bp\\b/g, '1,485-bp')
    .replace(/\\b2187bp\\b/g, '2,187-bp')
    .replace(/\\bNeuron Restricted\\b/g, 'Neuron-Restricted')
    .replace(/\\bssAAV TBK1\\b/g, 'ssAAV-TBK1')
    .replace(/\\bPre Safety Clearance\\b/g, '(Pre-Safety-Clearance)')
    .replace(/\\bKplus Selective\\b/g, 'K+-Selective')
    .replace(/\\bPre Polarity Gate\\b/g, '(Pre-Polarity Gate)')
    .replace(/\\bKplus\\b/g, 'K+')
    .replace(/\\b768bp\\b/g, '768-bp')
    .replace(/\\bIntron15\\b/g, 'Intron-15')
    .replace(/\\bPreissHandler\\b/g, 'Preiss-Handler')
    .replace(/\\bFTO Differentiated ACTL6B Cryptic Exon Splice Rescue Pre Mechanism Gate\\b/g, 'FTO-Differentiated ACTL6B 69-nt Cryptic-Exon Splice Rescue (Pre-Mechanism Gate)')
    .replace(/\\bMotor Neuron Specific INSR CE Splice Rescue Pre Spinal Origin Gate\\b/g, 'Motor-Neuron-Specific INSR 112-nt Cryptic-Exon Splice Rescue (Pre-Spinal Gate)');
  return out
    .replace(/(#[1-9]\\s+chr[0-9XY]+:)/g, m => 'Window ' + m)
    .replace(/\\b(Window|Windows|Trim)\\s+Window\\s+(#[1-9]\\b)/gi, (_, p, w) => p + ' ' + w)
    .replace(/\\b(initial gapmer )(#1)\\b/gi, (_, p, w) => p + 'Window ' + w);
}
function splitTopClauses(raw, sepRe){
  const s = String(raw || '').trim();
  if(!s) return [];
  const flags = sepRe.flags.includes('g') ? sepRe.flags : (sepRe.flags + 'g');
  const re = new RegExp(sepRe.source, flags);
  const depths = new Array(s.length).fill(0);
  let d = 0;
  for(let i = 0; i < s.length; i++){
    const ch = s[i];
    if(ch === '(' || ch === '[') d++;
    depths[i] = d;
    if((ch === ')' || ch === ']') && d > 0) d--;
  }
  const parts = [];
  let last = 0, m;
  while((m = re.exec(s)) !== null){
    if(depths[m.index] === 0 && m[0].length > 0){
      const chunk = s.slice(last, m.index).trim();
      if(chunk) parts.push(chunk);
      last = m.index + m[0].length;
    }
    if(m[0].length === 0) re.lastIndex++;
  }
  const tail = s.slice(last).trim();
  if(tail) parts.push(tail);
  return parts.length ? parts : [s];
}
function capClause(c){
  if(!c) return '';
  return (/^[a-z]/.test(c) && !/^(?:pLI|q48|rs\\d|tSTMN2|sST2|sALS|fALS|iPSC|i3Neuron|i3LMN|iNeuron|iMGL|iMicroglia|cADPR|cART|cfDNA|cGAS|cis-|altSFPQ|dHNN|dHMN|eIF2B|eEPSC|mEPSC|mNETT|mRNA|snRNA|snATAC|siRNA|lncRNA|miRNA|mtDNA|mSOD1|gC1q|hE06|hiPSC|ld-IL|p-tau|pQTL|mQTL|pLDDT|pSer|sCD25|sGPNMB|scAAV|ssAAV|scFv|smASO|smKCNQ2|tU7|dPSI|ddPCR|dPCR|qPCR|eQTL|sQTL|pNfH|pTDP-43|pSTAT|hSOD1|hUNC13A|rASO|rhIL|chr[0-9XY]|p\\.[A-Z]|[npqr]=)/.test(c)) ? (c[0].toUpperCase() + c.slice(1)) : c;
}
function formatGateList(rawStr, ctx, isKill){
  const raw = String(rawStr || '').trim();
  if(!raw) return '';
  let clauses = [];
  if(raw.includes('\\n')){
    clauses = raw.split(/\\n+/).map(x => x.replace(/^\\s*(?:[-*]|\\([0-9]+\\)|[0-9]+[.)])\\s*/, '').trim()).filter(Boolean);
  } else {
    const sep = isKill
      ? /,?\\s+OR\\s+|,\\s+or\\s+(?=(?:any|zero|null|failure|primary|grade|confirmed|unacceptable|persistent|lack|no\\b|inability|worsening|emergence|drop|significant|absence|loss|steric|inadequate|acute|flat|collapse)\\b)|,\\s+(?=inadequate\\s+cervical|acute\\s+human|acute\\s+neuron|flat\\s+ventilation|failure\\s+to\\s+engage|collapse\\s+of\\s+ex\\s+vivo|steric\\s+cis-eviction|>[0-9]+%\\s+2-plex)/
      : /\\s+\\+\\s+(?=(?:Stage\\s+[12]|prospective|dedicated|single-agent|companion|CLSI|NHP|human\\s+iPSC-neuron|6–9|<=3\\s+mg|oximetry|endogenous|factorial)\\b)|,\\s+followed\\s+by\\s+|,?\\s+AND\\s+(?!(?:TDP-43-intact|0%\\s+98-bp|across\\s+48))|,\\s+(?=establishes\\s+NHP)|,\\s+and\\s+(?=Stage\\s+2|factorial|passes\\s+genotype|confirms\\s+penetrance)/;
    clauses = splitTopClauses(raw, sep);
  }
  if(clauses.length <= 1) return `<p class="leading-relaxed text-[var(--foreground)]">${formatBulletBody(raw, ctx)}</p>`;
  return `<ul class="space-y-2">${clauses.map((c, idx) => {
    const linked = formatBulletBody(c, ctx).replace(/^(Stage\\s+[12]\\b[^(:<]{0,28})/, m => '<strong>' + m + '</strong>');
    const mark = isKill
      ? '<span class="font-mono font-bold text-[var(--error)] shrink-0">&bull;</span>'
      : `<span class="font-mono font-bold text-[var(--success)] shrink-0">${idx+1}.</span>`;
    return `<li class="flex items-baseline gap-2 leading-relaxed text-[var(--foreground)]">${mark}<span class="min-w-0 break-words">${linked}</span></li>`;
  }).join('')}</ul>`;
}
function formatNextTest(s, ctx){
  if(!s) return '';
  if(ENUM_LABELS[s]) return `<span class="text-[var(--muted-foreground)] italic">${esc(ENUM_LABELS[s])}</span>`;
  const raw = String(s).trim();
  const clauses = raw.includes('\\n')
    ? raw.split(/\\n+/).map(x => x.replace(/^\\s*(?:[-*]|\\([0-9]+\\)|[0-9]+[.)])\\s*/, '').trim()).filter(Boolean)
    : splitTopClauses(raw, /(?:[;:,]\\s+(?:(?:and|or|AND|OR)\\s+)?|\\s+)(?=\\([1234]\\)\\s)|;\\s+|,\\s+(?:then|followed by|before\\s+(?:any|advancing|initiating|executing|committing)|pairing\\s+|and\\s+testing\\s+)|\\s+\\+\\s+(?=(?:Stage\\s+[12]|dedicated|single-agent|companion|CLSI|NHP|factorial)\\b)/);
  if(clauses.length <= 1) return `<span class="leading-relaxed">${formatBulletBody(raw, ctx)}</span>`;
  if(clauses.every(c => /^\\([0-9]+\\)\\s/.test(c))){
    return `<ul class="space-y-1.5 mt-1.5 leading-relaxed">${clauses.map(c => {
      const m = /^\\(([0-9]+)\\)\\s*([\\s\\S]+)$/.exec(c);
      return `<li class="flex items-baseline gap-2"><span class="font-mono font-semibold text-[var(--primary)] shrink-0">(${m[1]})</span><span class="min-w-0 break-words">${formatBulletBody(m[2], ctx)}</span></li>`;
    }).join('')}</ul>`;
  }
  return `<ul class="list-disc pl-4 space-y-1.5 mt-1.5 leading-relaxed">${clauses.map(c => `<li class="break-words">${formatBulletBody(c.replace(/^\\([0-9]+\\)\\s*/, ''), ctx)}</li>`).join('')}</ul>`;
}
function ensurePeriod(c){
  const t = String(c || '').trim().replace(/[,;]+$/, '');
  return (!t || /[.!?:]$/.test(t)) ? t : (t + '.');
}
function topDepths(s){
  const dp = new Array(s.length).fill(0);
  let d = 0;
  for(let i = 0; i < s.length; i++){
    const ch = s[i];
    if(ch === '(' || ch === '[') d++;
    dp[i] = d;
    if((ch === ')' || ch === ']') && d > 0) d--;
  }
  return dp;
}
function renderBoldMarkup(linked){
  return String(linked || '').replace(/\\*\\*([^<>\\*]{1,80})\\*\\*/g, (_m, g1) => '<strong class="font-semibold text-[var(--foreground)]">' + g1 + '</strong>');
}
function splitTopSentences(s){
  const txt = String(s || '').trim();
  if(!txt) return [];
  const dp = topDepths(txt);
  const out = [];
  let start = 0;
  for(let i = 0; i < txt.length - 2; i++){
    if(txt[i] === '.' && dp[i] === 0 && txt[i + 1] === ' ' && /[A-Z0-9]/.test(txt[i + 2])){
      const pre = txt.slice(Math.max(start, i - 14), i);
      if(/(?:^|[\\s(])(?:et al|vs|cf|incl|approx|Fig|Figs|Suppl|Table|No|Dr|St|e\\.g|i\\.e)$/i.test(pre) || /(?:^|[\\s(])[A-Z]$/.test(pre)) continue;
      const seg = txt.slice(start, i + 1).trim();
      if(seg.length >= 30){
        out.push(seg);
        start = i + 2;
      }
    }
  }
  const tail = txt.slice(start).trim();
  if(tail){
    if(out.length && tail.length < 40) out[out.length - 1] += ' ' + tail;
    else out.push(tail);
  }
  return out;
}
function findTopColon(s, maxLen){
  const dp = topDepths(s);
  const lim = Math.min(maxLen, s.length - 4);
  for(let k = 2; k <= lim; k++){
    if(s[k] === ':' && dp[k] === 0 && /\\s/.test(s[k + 1])){
      const headCand = s.slice(0, k);
      if(/\\b(?:PMID|DOI|CID|OMIM|HGNC|MGI|NCT|https?)$/i.test(headCand)) continue;
      const cleanHead = headCand.replace(/\\b(?:et al|vs|Fig|Figs|Suppl|Table|No|Dr|St|e\\.g|i\\.e)\\.\\s+/gi, '');
      if(/\\.\\s+[A-Z]/.test(cleanHead)) return -1;
      return k;
    }
  }
  return -1;
}
function formatBulletBody(rawBody, ctx){
  const stripped = String(rawBody || '').replace(/^\\*\\*([^:\\*]{2,80}:)\\*\\*\\s*/, (_m, g1) => g1 + ' ').trim();
  const body = ensurePeriod(capClause(stripped));
  const cPos = findTopColon(body, 128);
  if(cPos > 0){
    const head = body.slice(0, cPos + 1);
    const rest = body.slice(cPos + 1).trim();
    if(rest){
      return `<strong class="font-semibold text-[var(--foreground)]">${renderBoldMarkup(escLink(head, ctx))}</strong> ${renderBoldMarkup(escLink(rest, ctx))}`;
    }
  }
  return renderBoldMarkup(escLink(body, ctx));
}
function formatProseParas(raw, ctx, gapCls='space-y-2', toneCls='text-[var(--foreground)]'){
  const txt = String(raw || '').trim();
  if(!txt) return '';
  const htmlBlocks = [];
  for(const blk of txt.split(/\\n\\n+/)){
    const b = blk.trim();
    if(!b) continue;
    if(/(?:^|\\n)\\s*-\\s+/.test(b)){
      const lines = b.split(/\\n+/).map(x => x.trim()).filter(Boolean);
      const introLines = [];
      const bulletLines = [];
      for(const ln of lines){
        if(/^[-*]\\s+/.test(ln)) bulletLines.push(ln.replace(/^[-*]\\s+/, '').trim());
        else if(!bulletLines.length) introLines.push(ln);
        else bulletLines[bulletLines.length - 1] += ' ' + ln;
      }
      if(introLines.length){
        htmlBlocks.push(`<p class="break-words">${renderBoldMarkup(escLink(introLines.join(' '), ctx))}</p>`);
      }
      if(bulletLines.length){
        htmlBlocks.push(`<ul class="space-y-1.5 pl-0.5">${bulletLines.map(bl => {
          if(bl.length >= 450){
            const cPos = findTopColon(bl, 128);
            const head = cPos > 0 ? bl.slice(0, cPos + 1).trim() : '';
            const rem = cPos > 0 ? bl.slice(cPos + 1).trim() : bl;
            const sents = splitTopSentences(rem);
            if(sents.length >= 3){
              const leadS = sents[0];
              const restP = sents.slice(1).map(s => `<p class="mt-1 break-words">${renderBoldMarkup(escLink(s, ctx))}</p>`).join('');
              return `<li class="flex items-baseline gap-2"><span class="font-mono font-bold text-[var(--primary)] shrink-0">&rsaquo;</span><div class="min-w-0 break-words">${head ? `<strong class="font-semibold text-[var(--foreground)]">${renderBoldMarkup(escLink(head, ctx))}</strong> ` : ''}${renderBoldMarkup(escLink(leadS, ctx))}${restP}</div></li>`;
            }
          }
          return `<li class="flex items-baseline gap-2"><span class="font-mono font-bold text-[var(--primary)] shrink-0">&rsaquo;</span><span class="min-w-0 break-words">${formatBulletBody(bl, ctx)}</span></li>`;
        }).join('')}</ul>`);
      }
      continue;
    }
    const renderEnumItem = it => {
      const m = /^\\(([0-9]+)\\)\\s*(.+)$/.exec(it.trim());
      const num = m ? m[1] : '&bull;';
      const rawBody = m ? m[2] : it;
      if(rawBody.length >= 340){
        const hdrColon = findTopColon(rawBody, Math.min(128, rawBody.length - 40));
        const hdr = hdrColon > 0 ? rawBody.slice(0, hdrColon + 1).trim() : '';
        const remB = hdrColon > 0 ? rawBody.slice(hdrColon + 1).trim() : rawBody;
        const semiSubs = splitTopClauses(remB, /;\\s+/);
        let subs = [];
        if(semiSubs.length >= 2){
          for(const ss of semiSubs){
            if(ss.length >= 260){
              const sents = splitTopSentences(ss);
              if(sents.length >= 2) subs.push(...sents);
              else subs.push(ss);
            } else {
              subs.push(ss);
            }
          }
        } else {
          subs = splitTopSentences(remB);
        }
        if(subs.length >= 2){
          return `<li class="flex items-baseline gap-2"><span class="font-mono font-semibold text-[var(--primary)] shrink-0">(${num})</span><div class="min-w-0 break-words">${hdr ? `<strong class="font-semibold text-[var(--foreground)]">${escLink(hdr, ctx)}</strong>` : ''}<ul class="list-disc pl-4 space-y-1 mt-1">${subs.map(sb => `<li class="break-words">${formatBulletBody(sb, ctx)}</li>`).join('')}</ul></div></li>`;
        }
      }
      return `<li class="flex items-baseline gap-2"><span class="font-mono font-semibold text-[var(--primary)] shrink-0">(${num})</span><span class="min-w-0 break-words">${formatBulletBody(rawBody, ctx)}</span></li>`;
    };
    if(/^\\(1\\)\\s/.test(b) && b.includes('(2) ')){
      const items = splitTopClauses(b, /[;,]\\s+(?:and\\s+)?(?=\\([2-9]\\)\\s)/);
      htmlBlocks.push(`<ul class="space-y-2 pl-0.5">${items.map(renderEnumItem).join('')}</ul>`);
      continue;
    }
    const dp0 = topDepths(b);
    let enumColon = -1;
    for(let i = 15; i < b.length - 20; i++){
      if(b[i] === ':' && dp0[i] === 0 && /^:\\s+\\(1\\)\\s/.test(b.slice(i)) && b.slice(i).includes('(2) ')){
        enumColon = i; break;
      }
    }
    if(enumColon > 0){
      const intro = b.slice(0, enumColon + 1).trim();
      const rest = b.slice(enumColon + 1).trim();
      const items = splitTopClauses(rest, /[;,]\\s+(?:and\\s+)?(?=\\([2-9]\\)\\s)/);
      let postNote = '';
      if(items.length >= 2){
        const lastIt = items[items.length - 1];
        const dpL = topDepths(lastIt);
        for(let i = 30; i < lastIt.length - 55; i++){
          if(lastIt[i] === '.' && dpL[i] === 0 && /^\\s+[A-Z]/.test(lastIt.slice(i + 1)) && !/\\b(?:et\\s+al|vs|v|e\\.g|i\\.e|incl|cf|Fig|Figs|[A-Z])$/.test(lastIt.slice(0, i))){
            postNote = lastIt.slice(i + 1).trim();
            items[items.length - 1] = lastIt.slice(0, i + 1).trim();
            break;
          }
        }
      }
      htmlBlocks.push(`<p class="break-words">${renderBoldMarkup(escLink(intro, ctx))}</p>`);
      htmlBlocks.push(`<ul class="space-y-2 pl-1">${items.map(renderEnumItem).join('')}</ul>`);
      if(postNote) htmlBlocks.push(`<p class="break-words">${renderBoldMarkup(escLink(postNote, ctx))}</p>`);
      continue;
    }
    const sents = [];
    let last = 0;
    for(let i = 0; i < b.length; i++){
      if(b[i] === '.' && dp0[i] === 0){
        const rem = b.slice(i + 1);
        const m = /^(\\s+)(?=[A-Z0-9#*])/.exec(rem);
        if(m && !/\\b(?:et\\s+al|vs|v|e\\.g|i\\.e|incl|cf|esp|Fig|Figs|Suppl|Ext|Ref|Refs|Eq|Tab|No|ca|approx|Dr|St|Prof|[A-Z])$/.test(b.slice(0, i))){
          const seg = b.slice(last, i + 1).trim();
          if(seg.length >= 55 && rem.trim().length >= 55){
            sents.push(seg);
            last = i + 1 + m[1].length;
          }
        }
      }
    }
    if(b.slice(last).trim()) sents.push(b.slice(last).trim());
    for(const st of sents){
      const semis = st.length >= 175 ? splitTopClauses(st, /;\\s+/) : [st];
      const merged = [];
      for(let idx = 0; idx < semis.length; idx++){
        const sm = semis[idx].trim();
        if(merged.length && (merged[merged.length - 1].length < 55 || sm.length < 55)){
          merged[merged.length - 1] = merged[merged.length - 1].replace(/\\.+$/, '') + '; ' + sm;
        } else {
          merged.push(idx > 0 ? capClause(sm) : sm);
        }
      }
      const fine = [];
      for(const seg of merged){
        if(seg.length >= 260){
          const subCl = splitTopClauses(seg, /,\\s+(?=whereas\\b|while\\b|alongside\\b|yet\\b|converging\\s+with\\b|complemented\\s+by\\b|corroborated\\s+by\\b|supported\\s+by\\b|accompanied\\s+by\\b|paired\\s+with\\b|in\\s+comparator\\b|and\\s+specific\\s+rare\\b|and\\s+FDA\\b|leaving\\b|motivating\\b|requiring\\b|confirming\\b|establishing\\b)/);
          let cur = '';
          for(const sc of subCl){
            if(!cur) cur = sc;
            else if(cur.length >= 95 && sc.length >= 95){ fine.push(ensurePeriod(cur)); cur = capClause(sc); }
            else cur = cur.replace(/\\.+$/, '') + ', ' + sc;
          }
          if(cur) fine.push(cur);
        } else {
          fine.push(seg);
        }
      }
      const splitLongParen = rawP => {
        const s = String(rawP || '');
        if(s.length < 280 || !s.includes('(')) return { main: s, notes: [] };
        let depth = 0, start = -1;
        const spans = [];
        for(let i = 0; i < s.length; i++){
          if(s[i] === '('){
            if(depth === 0) start = i;
            depth++;
          } else if(s[i] === ')'){
            depth = Math.max(0, depth - 1);
            if(depth === 0 && start >= 0){
              if(i - start + 1 >= 220) spans.push([start, i]);
              start = -1;
            }
          }
        }
        if(!spans.length) return { main: s, notes: [] };
        let out = '';
        let prev = 0;
        const notes = [];
        for(const [a, b] of spans){
          out += s.slice(prev, a);
          notes.push(s.slice(a + 1, b).trim());
          prev = b + 1;
        }
        out += s.slice(prev);
        out = out.replace(/\\s+([.,;:])/g, (_m, ch) => ch).replace(/\\s{2,}/g, ' ').trim();
        if(out.length < 45) return { main: s, notes: [] };
        return { main: out, notes };
      };
      for(let idx = 0; idx < fine.length; idx++){
        const pRaw = idx < fine.length - 1 ? ensurePeriod(fine[idx]) : fine[idx];
        const { main: p, notes: parenNotes } = splitLongParen(pRaw);
        const noteDrawer = parenNotes.length
          ? `<details class="audit-drawer rounded bg-[var(--background)] border border-[var(--card-border)] px-2.5 py-1.5 mt-1"><summary class="audit-sum text-xs select-none"><span class="audit-tri" aria-hidden="true"></span><span class="font-mono text-[var(--muted-foreground)]">Technical caveat &amp; source note (${parenNotes.length})</span></summary><div class="pt-1.5 mt-1.5 border-t border-[var(--card-border)] space-y-1 text-xs text-[var(--muted-foreground)]">${parenNotes.map(nt => `<p class="break-words">${renderBoldMarkup(escLink(nt, ctx))}</p>`).join('')}</div></details>`
          : '';
        const dpP = topDepths(p);
        let cIdx = -1;
        for(let k = 8; k <= Math.min(64, p.length - 40); k++){
          if(p[k] === ':' && dpP[k] === 0 && p[k + 1] === ' ' && !/\\b(?:DOI|PMID|CID|OMIM|HGNC|MGI|HR|OR)$/i.test(p.slice(0, k))){ cIdx = k; break; }
        }
        if(cIdx > 0){
          const lead = p.slice(0, cIdx + 1).replace(/^\\*\\*|\\*\\*$/g, '').trim();
          const tail = p.slice(cIdx + 1).trim();
          htmlBlocks.push(`<p class="break-words"><strong class="font-semibold text-[var(--foreground)]">${escLink(lead, ctx)}</strong> ${renderBoldMarkup(escLink(tail, ctx))}</p>${noteDrawer}`);
          continue;
        }
        htmlBlocks.push(`<p class="break-words">${renderBoldMarkup(escLink(p, ctx))}</p>${noteDrawer}`);
      }
    }
  }
  return `<div class="${gapCls} leading-relaxed text-xs ${toneCls}">${htmlBlocks.join('')}</div>`;
}
function riskStateBadge(st){
  if(st==='LOW') return '<span class="px-2 py-0.5 rounded font-mono font-semibold text-[var(--success)] border border-[var(--success)] text-xs shrink-0">&#10003; LOW CONCERN</span>';
  if(st==='MITIGATED') return '<span class="px-2 py-0.5 rounded font-mono font-semibold text-[var(--primary)] border border-[var(--primary)] text-xs shrink-0">&#9670; MITIGATED BY ROUTE / SELECTIVITY</span>';
  if(st==='GATE') return '<span class="px-2 py-0.5 rounded font-mono font-semibold text-[var(--warning)] border border-[var(--warning)] text-xs shrink-0">&#9651; VALIDATION REQUIRED</span>';
  return '<span class="px-2 py-0.5 rounded font-mono font-bold text-[var(--error)] border border-[var(--error)] text-xs shrink-0">&#9888; CLINICAL / PK LIMITATION</span>';
}
function certBadge(cert){
  const c = String(cert || 'Human Cohort / PK-PD');
  const col = (c.includes('Human RCT') || c.startsWith('Level 1')) ? 'text-[var(--success)] border-[var(--success)]'
    : ((c.includes('Human Cohort') || c.startsWith('Level 2')) ? 'text-[var(--primary)] border-[var(--primary)]'
    : (c.startsWith('Model') ? 'text-[var(--muted-foreground)] border-dashed border-[var(--border)]' : 'text-[var(--warning)] border-[var(--warning)]'));
  return `<span class="inline-block px-1.5 py-0.5 rounded border font-mono text-xs whitespace-nowrap ${col}">${esc(c)}</span>`;
}

const SHARED_PLATFORM_PRIORS = {
  it_moe_multiplex: {
    title: "Shared Intrathecal 2'-MOE Platform Priors (Chelation, Rostral Reach, NDEV dPCR & Endolysosomal Monitoring)",
    items: [
      [
        "Divalent-Cation Chelation & Mass Ceiling",
        "Targeting 6-9 mg total multiplex intrathecal dose (<=3 mg/strand in 5 mL artificial CSF) keeps the physiological divalent-cation-to-phosphorothioate backbone ratio at 8.536:1 (vs. 1.601:1 at 48 mg/5 mL, where acute chelation and dorsal root ganglion radiculotoxicity risks rise; compare clinical single-strand mass precedents of 12-50 mg nusinersen and 100 mg tofersen)."
      ],
      [
        "Rostral Cervical-to-Motor-Cortex Biodistribution",
        "Lumbar intrathecal dosing produces an estimated 0.15-0.58 mg-equivalent rostral reach at primary motor cortex (BA4) and cervical motor pools (modeled estimate). Stage 1 single-entity non-human primate biodistribution and ICH M3(R2) GLP toxicology must confirm >=50% cervical and BA4 target engagement before multiplex co-administration."
      ],
      [
        "Poisson NDEV dPCR Sensitivity Floor",
        "Across 120 modeled CSF neuron-derived extracellular vesicle (NDEV) digital PCR scenarios, only 12/120 achieve >=95% limit-of-detection sensitivity and 4/120 meet limit-of-quantification precision (modeled estimate). NDEV transcript readouts therefore serve as exploratory target-engagement companions alongside direct CSF protein or physiological pharmacodynamics."
      ],
      [
        "Postmortem Intrathecal ASO Endolysosomal Monitoring",
        "In postmortem human spinal cord proteomics following intrathecal DNA-gapmer treatment (BIIB078, PXD055796), 0/9,073 proteins cleared Benjamini-Hochberg FDR < 0.05, with a nominal trend in endolysosomal RNASET2 (+0.5082, HC3 p=0.0567) and DNASE2. Routine CSF endolysosomal and inflammatory surveillance remains warranted during Phase 1b dose escalation."
      ],
      [
        "Two-Axis Human IT PS-ASO CSF Sentinel (Axis A Shared Remodeling vs. Axis B IgM/JCHAIN)",
        "Cross-disease CSF proteomics across 34 non-overlapping adult SMA patients on 12 mg steric 2'-MOE nusinersen (PMID:40085221; PMID:37543540) replicates Axis A non-blood macrophage module remodeling from VALOR tofersen (PMID:41850233). Axis A is therefore not a steric-SSO kill-switch, whereas Axis B selective VALOR IGHM (11.66x, t_pred=+4.136, leverage 0.7215, p=1.45e-4) and JCHAIN (3.28x) track 3-year gapmer neuroinflammation. Because chemistry is confounded with 8.3x mass dose (100 vs 12 mg) and disease, Phase 1b trials must track CSF IGHM, JCHAIN, WBC, and total protein prospectively."
      ],
      [
        "13-Trial Interventional IT-ASO Spacing, DEVOTE Steric Bounds & Composite Sentinel",
        "Across 13 interventional clinical trials and 8 drugs (4 diseases), GENERATION HD1 (NCT03761849; PMID:38055260) bolus- and Q8W-IT-placebo-LP-controlled 120 mg Q8W vs Q16W increases CSF protein OAEs 13/263 vs 1/264 (RR=13.05, p=0.000838), all SAEs 50/263 vs 28/264 (p=0.00699), and Wk-21 CSF NfL (+31.89% vs +5.41%), though Q8W remains confounded with 2x annual load and wtHTT lowering. Universal cross-molecule lumbar CSF ng/mL trough caps are rejected on first principles (BIIB080 NCT03186989 PMID:37095250 115 mg Q12W harmonized 498.3 mg/yr reaches 7.82 ng/mL; n=14 UB=23.16% with 2/10 CSF protein OAEs). DEVOTE 50/28 mg steric 2'-MOE (NCT04089566 PMID:41634391; erratum PMID:42026265 Part B NfL-only) gives 0/263 strict-RCT neuro-SAEs (UB=1.39%; 0/309 incl. 46 open-label), 0/24 pre-tolerant adults (UB=14.25%), and 3/56 (5.36%) non-infantile CSF/ICP pressure OAEs (Part B 1/16, Part C 2/40). Because BIIB078 (PMID:39059407; PMID:40865525) raised CSF NfL (+32%/+31%, p=0.01), CSF CCL26, and CNS RNASET2 without clinically meaningful group routine WBC/protein changes, Phase 1b monitoring must pair routine labs with CSF NfL, CCL26, IGHM/GPNMB (PMID:41850233), and ventricular MRI."
      ]
    ]
  }
};

function r5StatusBadge(status, tone){
  const t = String(tone || 'partial').toLowerCase();
  const cls = t === 'strong'
    ? 'text-[var(--success)] border-[var(--success)]'
    : (t === 'risk'
      ? 'text-[var(--error)] border-[var(--error)] font-bold'
      : (t === 'gate'
        ? 'text-[var(--warning)] border-[var(--warning)]'
        : 'text-[var(--primary)] border-[var(--primary)]'));
  const sym = t === 'strong' ? '&#10003; ' : (t === 'risk' ? '&#9888; ' : (t === 'gate' ? '&#9651; ' : '&#9670; '));
  return `<span class="px-2 py-0.5 rounded border font-mono font-semibold text-xs whitespace-nowrap shrink-0 ${cls}">${sym}${esc(status)}</span>`;
}

function r5ToneBorder(tone){
  const t = String(tone || 'partial').toLowerCase();
  if(t === 'strong') return 'border-l-[var(--success)]';
  if(t === 'risk') return 'border-l-[var(--error)]';
  if(t === 'gate') return 'border-l-[var(--warning)]';
  return 'border-l-[var(--primary)]';
}

function countRefsInAudit(items){
  const rx = /\\b(?:PMID:\\d{5,9}|PMC\\d{6,9}|NCT\\d{8}|ACTRN\\d{14}|ISRCTN\\d{8}|CTR\\d{8}|WO20\\d{8}(?:[A-Z]\\d?)?|US\\d{7,11}(?:[A-Z]\\d?)?|CA\\d{7}(?:[A-Z]\\d?)?|GSE\\d{4,8}|PXD\\d{5,8}|10\\.\\d{4,9}\\/[^\\s,;)]+)\\b/g;
  const seen = new Set();
  (items || []).forEach(it => {
    const m = String((it && it[1]) || '').match(rx) || [];
    m.forEach(x => seen.add(x));
  });
  return seen.size;
}

function renderR5MiniTable(tbl, ctx){
  if(!tbl || !tbl.cols || !tbl.rows || !tbl.rows.length) return '';
  const ariaLbl = tbl.caption || 'Quantitative summary table';
  return `<div class="space-y-1.5 pt-1">
    ${tbl.caption ? `<div class="font-mono font-semibold text-xs text-[var(--muted-foreground)]">${esc(tbl.caption)}</div>` : ''}
    <div tabindex="0" role="region" aria-label="${esc(ariaLbl)}" class="tbl-region overflow-x-auto rounded border border-[var(--card-border)] bg-[var(--background)]">
      <table class="w-full text-xs border-collapse">
        ${tbl.caption ? `<caption class="sr-only">${esc(tbl.caption)}</caption>` : ''}
        <thead>
          <tr class="border-b border-[var(--border)] text-left font-mono text-[var(--muted-foreground)]">
            ${tbl.cols.map(c => `<th scope="col" class="py-1.5 px-2.5 font-semibold">${esc(c)}</th>`).join('')}
          </tr>
        </thead>
        <tbody class="divide-y divide-[var(--card-border)]">
          ${tbl.rows.map(row => `<tr class="align-top">${row.map((cell, ci) => `<td class="py-2 px-2.5 leading-snug ${ci===0 ? 'font-semibold text-[var(--foreground)]' : 'text-[var(--muted-foreground)]'}">${escLink(cell, ctx)}</td>`).join('')}</tr>`).join('')}
        </tbody>
      </table>
    </div>
  </div>`;
}

function renderR5Card(sec, idx, rId, secH){
  const fallbackKeys = ['target', 'tissue', 'modality', 'patient'];
  const fallbackNums = ['01', '02', '04', '05'];
  if(Array.isArray(sec)){
    const st = String(sec[0] || '');
    const body = String(sec[1] || '');
    const sp = st.split(': ');
    const anchorId = 'sec-5r-' + (fallbackKeys[idx] || String(idx));
    const numLbl = fallbackNums[idx] || ('0' + String(idx + 1));
    const hdrHtml = sp.length === 2 ? `<span class="font-mono text-xs text-[var(--primary)]">${esc(sp[0])}:</span> ${esc(sp[1])}` : esc(st);
    return `<section id="${anchorId}" tabindex="-1" class="r5-card bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-2.5">
      <div class="flex flex-wrap items-center gap-2 border-b border-[var(--card-border)] pb-2">
        <span class="px-1.5 py-0.5 rounded bg-[var(--background)] border border-[var(--border)] font-mono font-bold text-xs text-[var(--primary)]">${numLbl}</span>
        <${secH} class="text-sm font-semibold">${hdrHtml}</${secH}>
      </div>
      <div class="r5-prose">${formatProseParas(body, rId, 'space-y-2.5')}</div>
    </section>`;
  }
  const key = sec.key || fallbackKeys[idx] || String(idx);
  const num = sec.num || fallbackNums[idx] || ('0' + String(idx + 1));
  const anchorId = 'sec-5r-' + key;
  const metrics = Array.isArray(sec.metrics) ? sec.metrics : [];
  const bullets = Array.isArray(sec.bullets) ? sec.bullets : [];
  const tables = Array.isArray(sec.tables) ? sec.tables : [];
  const audits = Array.isArray(sec.audit_notes) ? sec.audit_notes : [];
  const refCnt = countRefsInAudit(audits);
  const mGridCols = metrics.length >= 4 ? 'sm:grid-cols-2 lg:grid-cols-4' : (metrics.length === 3 ? 'sm:grid-cols-2 lg:grid-cols-3' : 'sm:grid-cols-2');
  const metricsHtml = metrics.length
    ? `<div class="grid grid-cols-1 ${mGridCols} gap-2">${metrics.map(([k, v]) => `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-0.5">
        <div class="font-mono text-xs text-[var(--muted-foreground)]">${esc(k)}</div>
        <div class="r5-kpi-val font-semibold text-[var(--foreground)] break-words">${escLink(v, rId)}</div>
      </div>`).join('')}</div>`
    : '';
  const bulletsHtml = bullets.length
    ? `<ul class="r5-prose list-disc pl-4 space-y-2 text-xs text-[var(--foreground)] leading-relaxed">${bullets.map(([head, body]) => `<li class="break-words"><strong class="font-semibold text-[var(--foreground)]">${esc(head)}:</strong> ${escLink(body, rId)}</li>`).join('')}</ul>`
    : '';
  const tablesHtml = tables.length ? tables.map(t => renderR5MiniTable(t, rId)).join('') : '';
  const auditHtml = audits.length
    ? `<details class="r5-audit rounded-lg bg-[var(--background)] border border-[var(--card-border)] p-3">
        <summary class="r5-sum text-xs select-none">
          <span class="r5-tri" aria-hidden="true"></span>
          <span class="font-mono font-semibold text-[var(--foreground)]">Technical Breakdown, Sensitivity Checks &amp; Audit Notes</span>
          <span class="font-mono text-[var(--muted-foreground)]">(${audits.length} ${audits.length === 1 ? 'note' : 'notes'}${refCnt ? ' &middot; ' + refCnt + (refCnt === 1 ? ' ref' : ' refs') : ''})</span>
        </summary>
        <div class="pt-2.5 mt-2.5 border-t border-[var(--card-border)]">
          <div class="r5-prose space-y-3">
          ${audits.map(([lbl, txt]) => `<div class="space-y-1">
            <div class="font-semibold text-xs text-[var(--foreground)]">${esc(lbl)}</div>
            ${formatProseParas(txt, rId, 'space-y-1.5', 'text-[var(--muted-foreground)]')}
          </div>`).join('')}
          </div>
        </div>
      </details>`
    : '';
  const plat = (sec.platform_priors && SHARED_PLATFORM_PRIORS[sec.platform_priors]) ? SHARED_PLATFORM_PRIORS[sec.platform_priors] : null;
  const platHtml = plat
    ? `<details class="r5-audit rounded-lg bg-[var(--background)] border border-dashed border-[var(--border)] p-3">
        <summary class="r5-sum text-xs select-none">
          <span class="r5-tri" aria-hidden="true"></span>
          <span class="font-mono font-semibold text-[var(--muted-foreground)]">${esc(plat.title)}</span>
          <span class="font-mono text-[var(--muted-foreground)]">(${plat.items.length} shared priors)</span>
        </summary>
        <div class="pt-2.5 mt-2.5 border-t border-[var(--card-border)]">
          <div class="r5-prose space-y-2.5">
          ${plat.items.map(([lbl, txt]) => `<div class="space-y-1">
            <div class="font-semibold text-xs text-[var(--foreground)]">${esc(lbl)}</div>
            ${formatProseParas(txt, rId, 'space-y-1', 'text-[var(--muted-foreground)]')}
          </div>`).join('')}
          </div>
        </div>
      </details>`
    : '';
  return `<section id="${anchorId}" aria-labelledby="${anchorId}-h" tabindex="-1" class="r5-card bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-3">
    <div class="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--card-border)] pb-2">
      <div class="flex flex-wrap items-center gap-2 min-w-0">
        <span class="px-1.5 py-0.5 rounded bg-[var(--background)] border border-[var(--border)] font-mono font-bold text-xs text-[var(--primary)] shrink-0">${esc(num)}</span>
        <${secH} id="${anchorId}-h" class="text-sm font-semibold text-[var(--foreground)]"><span class="font-mono text-xs text-[var(--primary)]">${esc(sec.pillar)}:</span> ${esc(sec.title)}</${secH}>
      </div>
      ${sec.status ? r5StatusBadge(sec.status, sec.tone) : ''}
    </div>
    ${sec.bluf ? `<div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] border-l-4 ${r5ToneBorder(sec.tone)}">
      <p class="r5-prose text-xs font-medium text-[var(--foreground)] leading-relaxed">${escLink(sec.bluf, rId)}</p>
    </div>` : ''}
    ${metricsHtml}
    ${bulletsHtml}
    ${tablesHtml}
    ${auditHtml}
    ${platHtml}
  </section>`;
}

function _auditToggleScope(btn){
  return (btn && btn.closest && (btn.closest('#sec-5rs') || btn.closest('#d-content') || btn.closest('main'))) || document.getElementById('sec-5rs') || document.getElementById('d-content') || document.querySelector('main');
}

function syncR5ToggleButton(){
  if(typeof document === 'undefined') return;
  document.querySelectorAll('[data-toggle-5r-all]').forEach(btn => {
    const wrap = _auditToggleScope(btn);
    if(!wrap) return;
    const items = Array.from(wrap.querySelectorAll('details.r5-audit, details.audit-drawer'));
    if(!items.length){ btn.classList.add('hidden'); return; }
    btn.classList.remove('hidden');
    const allOpen = items.every(d => d.open);
    btn.setAttribute('aria-expanded', allOpen ? 'true' : 'false');
    btn.textContent = (allOpen ? 'Collapse all technical notes (' : 'Expand all technical notes (') + items.length + ')';
  });
}

function bindR5ControlsOnce(){
  if(typeof document === 'undefined' || typeof window === 'undefined' || window._r5ListenersBound) return;
  window._r5ListenersBound = true;
  document.addEventListener('click', e => {
    const raw = e.target;
    const el = raw && raw.closest ? raw : (raw && raw.parentElement ? raw.parentElement : null);
    const btn = el && el.closest ? el.closest('[data-toggle-5r-all]') : null;
    if(!btn) return;
    e.preventDefault();
    const wrap = _auditToggleScope(btn);
    if(!wrap) return;
    const expand = btn.getAttribute('aria-expanded') !== 'true';
    wrap.querySelectorAll('details.r5-audit, details.audit-drawer').forEach(d => { d.open = expand; });
    syncR5ToggleButton();
  });
  document.addEventListener('toggle', e => {
    const t = e.target;
    if(t && t.matches && t.matches('details.r5-audit, details.audit-drawer')) syncR5ToggleButton();
  }, { capture: true });
  let printPrevState = null;
  window.addEventListener('beforeprint', () => {
    const items = Array.from(document.querySelectorAll('details.r5-audit, details.audit-drawer'));
    printPrevState = items.map(d => d.open);
    items.forEach(d => { d.open = true; });
  });
  window.addEventListener('afterprint', () => {
    if(!printPrevState) return;
    const items = Array.from(document.querySelectorAll('details.r5-audit, details.audit-drawer'));
    items.forEach((d, i) => { if(i < printPrevState.length) d.open = printPrevState[i]; });
    printPrevState = null;
    syncR5ToggleButton();
  });
}

function setDossierSlice(sl){
  const nextSl = sl || 'ALL';
  dossierSlice = (nextSl !== 'ALL' && dossierSlice === nextSl) ? 'ALL' : nextSl;
  if(sl === 'ALL') dossierLens = 'ALL';
  renderDossierSidebar();
}
function resetDossierNav(){
  const sEl = document.getElementById('d-search');
  if(sEl) sEl.value = '';
  dossierLens = 'ALL';
  setDossierSlice('ALL');
}
function setDossierLens(lk){
  dossierLens = lk || 'ALL';
  renderDossierSidebar();
}
function firstGateSummary(txt){
  const raw = String(txt || '').trim();
  if(!raw) return '';
  const s = raw.split(/\\n+/).map(x => x.trim()).filter(Boolean)[0].replace(/^-\\s*/, '').trim();
  if(!s) return '';
  let depth = 0, cut = -1;
  for(let i = 0; i < s.length - 1; i++){
    const ch = s[i];
    if(ch === '(' || ch === '[') depth++;
    else if((ch === ')' || ch === ']') && depth > 0) depth--;
    else if(depth === 0 && (ch === '.' || ch === '!' || ch === '?') && s[i + 1] === ' ' && i >= 25){
      const pre = s.slice(Math.max(0, i - 6), i + 1);
      if(!/(?:et al|vs|cf|Fig|Figs|Suppl|Dr|No|e\\.g|i\\.e)\\.$/.test(pre) && /[A-Z0-9]/.test(s[i + 2] || '')){
        cut = i + 1;
        break;
      }
    }
  }
  return cut > 0 ? s.slice(0, cut) : s;
}
function renderEdgeRibbon(s, cid, compact=false){
  if(!s || !s.edge_text) return '';
  const k = s.edge_kind || 'HIGH_HURDLE_WATCHLIST';
  const pillCls = k === 'FALSIFIED_TRAP'
    ? 'text-[var(--error)] border-[var(--error)]'
    : (k === 'TIER4_PARKED_WATCHLIST'
      ? 'text-[var(--muted-foreground)] border-[var(--border)]'
      : (k === 'HIGH_HURDLE_WATCHLIST'
        ? 'text-[var(--warning)] border-[var(--warning)]'
        : 'text-[var(--primary)] border-[var(--primary)]'));
  const rawTxt = compact ? firstGateSummary(s.edge_text) : s.edge_text;
  return `<div class="${compact?'p-2.5':'p-3.5'} rounded-lg bg-[var(--content)] border border-[var(--card-border)] space-y-1.5 text-xs">
    <div><span class="inline-block px-1.5 py-0.5 rounded border font-mono font-semibold ${pillCls}">${esc(s.edge_label)}</span></div>
    <div class="leading-relaxed text-[var(--foreground)]">${escLink(rawTxt, cid)}</div>
  </div>`;
}
function toggleDossierRail(){
  const a = document.getElementById('d-aside');
  if(!a) return;
  const wasHidden = a.classList.contains ? a.classList.contains('hidden') : false;
  a.classList.toggle('hidden');
  if(wasHidden) a.classList.add('flex','flex-col');
  try {
    document.querySelectorAll('[data-toggle-d-rail]').forEach(b => b.setAttribute('aria-expanded', wasHidden ? 'true' : 'false'));
  } catch(_e) {}
}
function openDossier(rawId){
  if(!rawId) return;
  const res = (typeof resolveCandidateId === 'function') ? resolveCandidateId(rawId) : null;
  const id = res ? res.id : String(rawId).replace(/\\.[0-9]+$/, '');
  if(res && res.sub && typeof pendingDossierSec !== 'undefined' && !pendingDossierSec) pendingDossierSec = 'subcard-' + res.sub;
  if(!DATA_PORT.some(x=>x.id===id)) return;
  dossierId = id;
  selectedId = id;
  try {
    if(typeof window !== 'undefined' && window.innerWidth && window.innerWidth < 768){
      const a = document.getElementById('d-aside');
      if(a && a.classList) a.classList.add('hidden');
    }
  } catch(_e) {}
  if(activeTab === 'dossiers'){
    renderDossierMain();
    const secId = (typeof pendingDossierSec !== 'undefined' && pendingDossierSec) ? pendingDossierSec : '';
    if(typeof pendingDossierSec !== 'undefined') pendingDossierSec = '';
    if(typeof scrollViewportTo === 'function') scrollViewportTo(secId || 'view-dossiers', Boolean(secId));
    else { try { if(typeof window !== 'undefined' && window.scrollTo) window.scrollTo(0, 0); } catch(_e) {} }
    if(typeof commitHistory === 'function') commitHistory('push', '#dossier/' + (res && res.sub ? res.sub : id));
    return;
  }
  if(typeof pendingScrollId !== 'undefined' && !(typeof pendingDossierSec !== 'undefined' && pendingDossierSec)){
    pendingScrollId = 'view-dossiers';
  }
  switchTab('dossiers', 'push', '#dossier/' + (res && res.sub ? res.sub : id));
}

function renderSummaryDomainPanels(r){
  const isFull = (typeof DATA_SUB !== 'undefined');
  const subH = isFull ? 'h3' : 'h2';
  let out = '';
  const isBadCisRow = x => String(x.st || '').startsWith('FAIL') || String(x.st || '').startsWith('WARN');
  const cisRows = (typeof DATA_CIS !== 'undefined')
    ? DATA_CIS.filter(c => c.pid === r.id || c.sc === r.id).sort((a,b)=>(b.lead-a.lead)||(Number(isBadCisRow(a))-Number(isBadCisRow(b)))||(a.rk-b.rk))
    : [];
  if(cisRows.length){
    const jumpBtn = isFull
      ? `<button type="button" data-jump-intervals="${esc(r.id)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs cursor-pointer">Inspect Splice Windows &rarr;</button>`
      : (location.protocol !== 'about:' ? `<a href="../CARBON_ALS_INTERACTIVE_EXPLORER.html#intervals/${esc(r.id)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs">Inspect Splice Windows in Explorer &rarr;</a>` : '');
    out += `<div id="sec-cis" tabindex="-1" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-2.5">
      <div class="flex items-center justify-between gap-2 flex-wrap">
        <${subH} class="text-sm font-semibold">GRCh38 Splice-Target Windows (${cisRows.length} Target Window${cisRows.length>1?'s':''})</${subH}>
        ${jumpBtn}
      </div>
      <div tabindex="0" role="region" aria-label="GRCh38 Splice-Target Windows table" class="tbl-region overflow-x-auto"><table class="w-full text-left border-collapse text-xs">
        <caption class="sr-only">GRCh38 Splice-Target Windows for ${esc(r.name)}</caption>
        <thead><tr class="border-b border-[var(--border)] text-[var(--muted-foreground)]">
          <th scope="col" class="py-1.5 px-2">Target Window</th><th scope="col" class="py-1.5 px-2">GRCh38 Coordinate</th><th scope="col" class="py-1.5 px-2">Cis-Mechanism</th>
          <th scope="col" class="py-1.5 px-2" title="Modeled 2'-O-MOE PO/PS Tm, free energy, and max AlphaGenome AVI Phred">Tm / &Delta;G37 / AVI</th><th scope="col" class="py-1.5 px-2" title="mRNA = spliced 0-mm·1-mm·wobble genes; pre = pre-mRNA 0-mm·1-mm(<=50bp)·wobble·2-mm(<=25bp)·1nt-bulge·18nt-subcore">mRNA &amp; Pre-mRNA Hits</th><th scope="col" class="py-1.5 px-2">Safety Verdict &amp; Browsers</th>
        </tr></thead>
        <tbody class="divide-y divide-[var(--card-border)]">${cisRows.map(c => {
          const loP = Math.max(1, Number(c.lo)-250), hiP = Number(c.hi)+250;
          const ensUrl = `https://www.ensembl.org/Homo_sapiens/Location/View?r=${c.chr.replace('chr','')}:${c.lo}-${c.hi}`;
          const atlUrl = `https://deepmind.google.com/science/alphagenome/atlas?q=${c.chr}:${loP}-${hiP}&m=locus&lItems=avi,section:RNA_SEQ,section:SPLICE_JUNCTIONS,section:DNASE`;
          const ucscUrl = `https://genome.ucsc.edu/cgi-bin/hgTracks?db=hg38&position=${c.chr}:${loP}-${hiP}`;
          const stB = (typeof statusBadge === 'function') ? statusBadge(c.st, c) : `<span class="font-mono">${esc(humanizeEnum(c.st))}</span>`;
          return `<tr class="align-top">
            <td class="py-2 px-2 font-mono">${c.lead?'<span class="text-[var(--success)] font-bold">&#9733; Lead</span>':'<span class="text-[var(--muted-foreground)]">Alt</span>'} &middot; <strong>${esc(c.gene)} &middot; Window #${c.rk}</strong></td>
            <td class="py-2 px-2 font-mono"><div class="whitespace-nowrap">${mkExtA(ensUrl, esc(c.iv))}</div><div class="text-[var(--muted-foreground)]">(${c.len}bp)</div></td>
            <td class="py-2 px-2">${esc(humanizeEnum(c.mode))}</td>
            <td class="py-2 px-2 font-mono tabular-nums">${c.tm}&deg;C &middot; ${c.dg} &middot; AVI=${c.avi}</td>
            <td class="py-2 px-2 font-mono tabular-nums" title="mRNA 0-mm·1-mm·wobble · pre-mRNA 0-mm·1-mm(<=50bp)·wobble·2-mm(<=25bp)·1nt-bulge·18nt-subcore">mRNA ${esc(c.sp).replaceAll('/',' \u00b7 ')} &middot; pre ${esc(c.pm).replaceAll('/',' \u00b7 ')}</td>
            <td class="py-2 px-2 font-mono whitespace-nowrap">${stB} &middot; ${mkExtA(atlUrl, 'Atlas &nearr;')} &middot; ${mkExtA(ucscUrl, 'UCSC &nearr;')}</td>
          </tr>`;
        }).join('')}</tbody>
      </table></div>
      <div class="text-[var(--muted-foreground)] font-mono text-xs pt-1 border-t border-[var(--card-border)]">Key: mRNA = spliced 0-mm&middot;1-mm&middot;wobble genes &middot; pre = pre-mRNA 0-mm / 1-mm(&le;50bp SS) / wobble / 2-mm(&le;25bp) / 1-nt bulge / 18-nt sub-core (1-based GRCh38 target windows).</div></div>`;
  }
  if(!isFull && location.protocol !== 'about:'){
    const isSubCand = ['EALS-014','EALS-015','EALS-023','EALS-017','EALS-018'].includes(r.id);
    const isNygcCand = /^EALS-0(?:3[4-9]|4[0-2])$/.test(r.id);
    if(isSubCand || isNygcCand){
      const panelNote = isSubCand
        ? 'Interactive single-gene subunit cards are available in the full 7-view Explorer.'
        : 'Interactive 3-region NYGC RNA-seq profiles are available in the full 7-view Explorer.';
      out += `<div class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3 flex items-center justify-between gap-2 flex-wrap text-xs">
        <span class="text-[var(--muted-foreground)]">${panelNote}</span>
        <a href="../CARBON_ALS_INTERACTIVE_EXPLORER.html#dossier/${esc(r.id)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono cursor-pointer">Open in Full Explorer &rarr;</a>
      </div>`;
    }
  }
  const subRows = isFull ? DATA_SUB.filter(x => x.par === r.id) : [];
  if(subRows.length){
    const subMatRows = subRows.map(sn => {
      const vcol = sn.vraw.startsWith('KEEP')?'text-[var(--warning)] border-[var(--warning)]':(sn.vraw.startsWith('RECLASSIFY')?'text-[var(--primary)] border-[var(--primary)]':'text-[var(--error)] border-[var(--error)]');
      return `<tr class="align-top">
        <td class="py-1.5 px-2 font-mono whitespace-nowrap"><a href="#subcard-${esc(sn.id)}" data-scroll-sec="subcard-${esc(sn.id)}" class="font-bold text-[var(--link)] hover:underline">${esc(sn.gene)}</a> <span class="text-[var(--muted-foreground)]">${esc(sn.id)}</span></td>
        <td class="py-1.5 px-2 whitespace-nowrap"><span class="px-1.5 py-0.5 rounded border font-mono font-semibold text-xs ${vcol}">${esc(sn.vlbl)}</span></td>
        <td class="py-1.5 px-2 font-mono whitespace-nowrap">${esc(sn.tdl)}</td>
        <td class="py-1.5 px-2 font-mono tabular-nums">${esc(sn.gnomad_kpi || '')}</td>
        <td class="py-1.5 px-2 font-mono tabular-nums">${esc(sn.depmap_kpi || '')}</td>
        <td class="py-1.5 px-2 text-[var(--foreground)]">${escLink(sn.ruling_1line || sn.role, sn.gene)}</td>
      </tr>`;
    }).join('');
    out += `<div id="sec-subunits" tabindex="-1" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-3">
      <div class="flex items-center justify-between gap-2 flex-wrap">
        <${subH} class="text-sm font-semibold">Subunit &amp; Selectivity Gene Dissection (${subRows.length} Genes &middot; NIH IDG TDL &amp; TSA)</${subH}>
        <span class="font-mono text-xs text-[var(--muted-foreground)]">Side-by-Side Comparison Matrix &middot; Single-Gene Cards</span>
      </div>
      <div tabindex="0" role="region" aria-label="Subunit and selectivity comparison matrix" class="tbl-region overflow-x-auto border border-[var(--card-border)] rounded-lg bg-[var(--background)]">
        <table class="w-full text-left border-collapse text-xs">
          <caption class="sr-only">Side-by-Side Subunit Comparison Matrix for ${esc(r.name)}</caption>
          <thead><tr class="border-b border-[var(--border)] text-[var(--muted-foreground)]">
            <th scope="col" class="py-1.5 px-2">Gene</th><th scope="col" class="py-1.5 px-2">Verdict</th><th scope="col" class="py-1.5 px-2">IDG TDL</th>
            <th scope="col" class="py-1.5 px-2">gnomAD v4.1</th><th scope="col" class="py-1.5 px-2">Essentiality</th><th scope="col" class="py-1.5 px-2">1-Line Ruling</th>
          </tr></thead>
          <tbody class="divide-y divide-[var(--card-border)]">${subMatRows}</tbody>
        </table>
      </div>
      <div class="cq-2-wide gap-3">${subRows.map(sn => {
        const vcol = sn.vraw.startsWith('KEEP')?'text-[var(--warning)] border-[var(--warning)]':(sn.vraw.startsWith('RECLASSIFY')?'text-[var(--primary)] border-[var(--primary)]':'text-[var(--error)] border-[var(--error)]');
        const gPills = genePortalPills(sn.gene);
        const snAuditParts = [
          ['1. Human Genetic Constraint & Essentiality (TSA)', sn.gnomad],
          ['2. 3D Structural Pocket & Tractability', sn.drug],
          ['3. Full Single-Gene Adjudication Rationale', sn.vbody],
        ].filter(([, t]) => t && String(t).trim());
        const snRefCnt = countRefsInAudit(snAuditParts);
        const snRefPill = snRefCnt ? `<span class="font-mono text-[var(--muted-foreground)]">(${snRefCnt} ref${snRefCnt === 1 ? '' : 's'})</span>` : '';
        return `<div id="subcard-${esc(sn.id)}" tabindex="-1" class="cq-pane p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] space-y-2.5">
          <div class="flex items-start justify-between gap-2 flex-wrap border-b border-[var(--card-border)] pb-2">
            <div class="min-w-0">
              <div class="flex items-center gap-1.5 flex-wrap" title="ExploreALS Subunit ${esc(sn.id)}">
                <span class="font-mono font-bold text-sm">${esc(sn.gene)}</span>
                <span class="font-mono text-xs text-[var(--muted-foreground)]">${esc(sn.id)}</span>
                ${gPills?`<span class="font-mono text-xs">${gPills}</span>`:''}
              </div>
              <div class="text-xs text-[var(--muted-foreground)] mt-0.5 leading-normal">${esc(sn.role)}</div>
            </div>
            <div class="flex flex-wrap items-center gap-1">${tdlBadge(sn.tdl)}${tsaSubBadge(sn.tsa)}<span class="px-1.5 py-0.5 rounded border font-mono font-semibold text-xs ${vcol}">${esc(sn.vlbl)}</span></div>
          </div>
          <div class="cq-3 gap-1.5 text-xs">
            <div class="p-2 rounded bg-[var(--card)] border border-[var(--card-border)]"><div class="font-mono text-[var(--muted-foreground)]">gnomAD v4.1</div><div class="kpi-val font-semibold text-[var(--foreground)] mt-0.5">${esc(sn.gnomad_kpi || '')}</div></div>
            <div class="p-2 rounded bg-[var(--card)] border border-[var(--card-border)]"><div class="font-mono text-[var(--muted-foreground)]">Essentiality / KO</div><div class="kpi-val font-semibold text-[var(--foreground)] mt-0.5">${esc(sn.depmap_kpi || '')}</div></div>
            <div class="p-2 rounded bg-[var(--card)] border border-[var(--card-border)]"><div class="font-mono text-[var(--muted-foreground)]">3D &amp; Tractability</div><div class="kpi-val font-semibold text-[var(--foreground)] mt-0.5">${esc(sn.pocket_kpi || '')}</div></div>
          </div>
          <p class="prose-body text-xs text-[var(--foreground)] leading-relaxed">${escLink(sn.ruling_bluf || sn.vbody, sn.gene)}</p>
          <details class="audit-drawer rounded bg-[var(--card)] border border-[var(--card-border)] p-2.5">
            <summary class="audit-sum text-xs select-none"><span class="audit-tri" aria-hidden="true"></span><span class="font-mono font-semibold text-[var(--foreground)]">Technical Breakdown: Genetics, 3D Pocket &amp; Full Rationale</span>${snRefPill}</summary>
            <div class="pt-2 mt-2 border-t border-[var(--card-border)] space-y-2.5">
              ${snAuditParts.map(([lbl, txt]) => `<div class="prose-body space-y-1"><div class="font-mono font-semibold text-xs text-[var(--muted-foreground)]">${esc(lbl)}</div>${formatProseParas(txt, sn.gene, 'space-y-1.5', 'text-[var(--muted-foreground)]')}</div>`).join('')}
            </div>
          </details>
        </div>`;
      }).join('')}</div></div>`;
  }
  if(typeof DATA_NYGC !== 'undefined' && typeof NYGC_GENE_TO_ID !== 'undefined'){
    const gKey = Object.keys(NYGC_GENE_TO_ID).find(g => NYGC_GENE_TO_ID[g] === r.id);
    if(gKey && DATA_NYGC[gKey]){
      const regDefs = [['Spinal_Cord_Cervical','Cervical Cord'],['Spinal_Cord_Lumbar','Lumbar Cord'],['Cortex_Motor','Motor Cortex']];
      const allGenes = Object.keys(DATA_NYGC);
      const cmpRows = allGenes.map(g => {
        const pid = NYGC_GENE_TO_ID[g];
        const dc = DATA_NYGC[g]['Spinal_Cord_Cervical'], dl = DATA_NYGC[g]['Spinal_Cord_Lumbar'], dm = DATA_NYGC[g]['Cortex_Motor'];
        const hi = g === gKey ? 'bg-[var(--content)] font-semibold' : '';
        const dd = (dc.p < 0.05 && dc.sp > 0.25) ? ' <span class="px-1 rounded border border-[var(--warning)] text-[var(--warning)] font-mono text-xs" title="Non-significant in small n=9 ALS-SOD1/FUS; junction RT-ddPCR required">ddPCR</span>' : '';
        return `<tr class="align-middle ${hi}">
          <td class="py-1 px-2 font-mono"><button type="button" data-open-dossier="${esc(pid)}" class="text-[var(--link)] hover:underline font-semibold cursor-pointer">${esc(g)} (${esc(pid)})</button></td>
          <td class="py-1 px-2 font-mono tabular-nums">${dc.b>=0?'+':''}${dc.b.toFixed(3)} <span class="text-[var(--muted-foreground)]">(p=${dc.p<0.001?dc.p.toExponential(1):dc.p.toFixed(3)})</span></td>
          <td class="py-1 px-2 font-mono tabular-nums whitespace-nowrap">${dc.sp.toFixed(2)}${dd}</td>
          <td class="py-1 px-2 font-mono tabular-nums">${dc.tail.toFixed(2)}%</td>
          <td class="py-1 px-2 font-mono tabular-nums">${dl.b>=0?'+':''}${dl.b.toFixed(3)} <span class="text-[var(--muted-foreground)]">(p=${dl.p<0.001?dl.p.toExponential(1):dl.p.toFixed(3)})</span></td>
          <td class="py-1 px-2 font-mono tabular-nums">${dm.b>=0?'+':''}${dm.b.toFixed(3)} <span class="text-[var(--muted-foreground)]">(p=${dm.p<0.001?dm.p.toExponential(1):dm.p.toFixed(3)})</span></td>
        </tr>`;
      }).join('');
      out += `<div id="sec-nygc" tabindex="-1" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-2.5">
        <div class="flex items-center justify-between gap-2 flex-wrap">
          <${subH} class="text-sm font-semibold">NYGC 3-Region Postmortem RNA-Seq Profile: ${esc(gKey)} (${mkExtA('https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE153960','GSE153960')} &middot; ${mkExtA('https://pubmed.ncbi.nlm.nih.gov/36482247/','PMID:36482247')})</${subH}>
          <span class="font-mono text-xs text-[var(--muted-foreground)]">&#9679; Empirical Donor-Level RIN+GC OLS</span>
        </div>
        <div class="cq-3 gap-2.5 text-xs">${regDefs.map(([rk, rlbl]) => {
          const d = DATA_NYGC[gKey][rk], m = DATA_NYGC_META[rk];
          const sigNeg = d.b < 0 && d.p < 0.05, sigPos = d.b > 0 && d.p < 0.05;
          const dotCol = sigNeg ? 'var(--primary)' : (sigPos ? 'var(--warning)' : 'var(--muted-foreground)');
          const ptPct = Math.max(4, Math.min(96, ((Math.max(-0.6, Math.min(0.6, d.b)) + 0.6) / 1.2) * 100));
          const sL = Math.min(50, ptPct), sW = Math.max(1, Math.abs(ptPct - 50));
          const ddpcrTag = (d.p < 0.05 && d.sp > 0.25) ? ' <span class="px-1 rounded border border-[var(--warning)] text-[var(--warning)] text-xs" title="Non-significant in small n=9 ALS-SOD1/FUS (underpowered for equivalence); junction RT-ddPCR required">ddPCR</span>' : '';
          return `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1 font-mono tabular-nums">
            <div class="flex items-center justify-between"><strong>${rlbl}</strong><span class="text-[var(--muted-foreground)]">N=${m.ntot} (${m.ntdp} TDP/${m.nctrl} Ctrl/${m.nsod} SOD1)</span></div>
            <div>RIN+GC &beta; = <strong>${d.b>=0?'+':''}${d.b.toFixed(3)}</strong> (p=${d.p<0.001?d.p.toExponential(1):d.p.toFixed(3)}) &middot; SOD1/FUS p=${d.sp.toFixed(2)}${ddpcrTag}</div>
            <div class="relative w-full h-3 rounded bg-[var(--card)] border border-[var(--card-border)] overflow-hidden">
              <div class="absolute top-0 bottom-0 w-px bg-[var(--foreground)] opacity-40" style="left:50%"></div>
              <div class="absolute" style="left:${sL.toFixed(1)}%;width:${sW.toFixed(1)}%;top:5px;height:2px;background:${dotCol}"></div>
              <div class="absolute rounded-full" style="left:${ptPct.toFixed(1)}%;top:2.5px;width:7px;height:7px;margin-left:-3.5px;background:${dotCol}"></div>
            </div>
            <div class="text-[var(--muted-foreground)]">tSTMN2 &beta;=${d.tb>=0?'+':''}${d.tb.toFixed(2)} (p=${d.tp<0.001?d.tp.toExponential(1):d.tp.toFixed(3)}) &middot; Tail ${d.tail.toFixed(2)}%</div>
          </div>`;
        }).join('')}</div>
        <details class="rounded bg-[var(--background)] border border-[var(--card-border)] px-3 py-2 text-xs">
          <summary class="cursor-pointer font-mono text-xs text-[var(--link)] flex flex-wrap items-center justify-between gap-2 select-none"><span>Compare All 9 Cryptic-Splicing &amp; APA Candidates Across NYGC Cervical (N=206), Lumbar (N=181) &amp; Motor Cortex (N=120)</span><span class="text-[var(--muted-foreground)]">EALS-034 &ndash; EALS-042 Cross-Region Table</span></summary>
          <div tabindex="0" role="region" aria-label="NYGC 3-Region Postmortem RNA-Seq Comparison table" class="tbl-region pt-2 mt-2 border-t border-[var(--card-border)] overflow-x-auto">
            <table class="w-full text-left border-collapse text-xs">
              <caption class="sr-only">NYGC 3-Region Postmortem RNA-Seq Comparison Across Nine Cryptic-Splicing and APA Candidates</caption>
              <thead><tr class="border-b border-[var(--border)] text-[var(--muted-foreground)]">
                <th scope="col" class="py-1 px-2">Gene (ID)</th><th scope="col" class="py-1 px-2">Cervical &beta; (adj p)</th><th scope="col" class="py-1 px-2">Cervical SOD1/FUS p</th>
                <th scope="col" class="py-1 px-2">Cervical Tail %</th><th scope="col" class="py-1 px-2">Lumbar &beta; (adj p)</th><th scope="col" class="py-1 px-2">Motor Cortex &beta; (adj p)</th>
              </tr></thead>
              <tbody class="divide-y divide-[var(--card-border)]">${cmpRows}</tbody>
            </table>
          </div>
        </details></div>`;
    }
  }
  return out;
}

function getFilteredDossierList(){
  const qEl = document.getElementById('d-search');
  const q = qEl ? qEl.value.trim() : '';
  const activeLensObj = (dossierLens !== 'ALL' && typeof DATA_LENSES !== 'undefined') ? DATA_LENSES.find(l => l.k === dossierLens) : null;
  const scored = [];
  for(let i = 0; i < DATA_PORT.length; i++){
    const r = DATA_PORT[i];
    if(activeLensObj && !activeLensObj.ids.includes(r.id)) continue;
    if(dossierSlice === 'T12' && r.tier !== 'TIER_1_ACTIONABLE_NOW' && r.tier !== 'TIER_2_FOCUSED_GATE_FIRST') continue;
    if(dossierSlice === 'WATCH' && r.tier !== 'TIER_3_EXPLORATORY_DISCOVERY') continue;
    if(dossierSlice === 'PARK' && r.tier !== 'TIER_4_PARKED_INSUFFICIENT_EVIDENCE') continue;
    if(dossierSlice === 'BIO' && r.tier !== 'BIOMARKER_BENCHMARK_ONLY' && r.tier !== 'COMPANION_PROTOCOL_ONLY') continue;
    if(dossierSlice === 'BENCH' && !(r.tier === 'BIOMARKER_BENCHMARK_ONLY' && r.epi === 'ESTABLISHED_BENCHMARK')) continue;
    if(dossierSlice === 'BIOM' && !(r.tier === 'BIOMARKER_BENCHMARK_ONLY' && r.epi === 'CANDIDATE_BIOMARKER')) continue;
    if(dossierSlice === 'PROTO' && r.tier !== 'COMPANION_PROTOCOL_ONLY') continue;
    if(dossierSlice === 'DROP' && r.tier !== 'DROPPED_FALSIFIED_EXCLUDED') continue;
    if(!q){ scored.push({r: r, tier: 9}); continue; }
    const sObj = (typeof DATA_SUM !== 'undefined' && DATA_SUM[r.id]) ? DATA_SUM[r.id] : null;
    const hTxt = sObj ? ((sObj.hyp || '') + ' ' + (sObj.verdict || '') + ' ' + (sObj.edge_text || '')) : '';
    const snTxt = (typeof DATA_SUB !== 'undefined') ? DATA_SUB.filter(sn => sn.par === r.id).map(sn => sn.id + ' ' + sn.gene + ' ' + sn.role).join(' ') : '';
    const m = matchCandidateQuery(r, q, r.tier + ' ' + hTxt + ' ' + snTxt);
    if(m.ok) scored.push({r: r, tier: m.tier});
  }
  if(q) scored.sort((a, b) => (a.tier - b.tier) || (a.r.rk - b.r.rk));
  return scored.map(x => x.r);
}

function renderDossierSidebar(){
  const nT1 = DATA_PORT.filter(r => r.tier === 'TIER_1_ACTIONABLE_NOW').length;
  const nT12 = DATA_PORT.filter(r => r.tier === 'TIER_1_ACTIONABLE_NOW' || r.tier === 'TIER_2_FOCUSED_GATE_FIRST').length;
  const nT3 = DATA_PORT.filter(r => r.tier === 'TIER_3_EXPLORATORY_DISCOVERY').length;
  const nT4 = DATA_PORT.filter(r => r.tier === 'TIER_4_PARKED_INSUFFICIENT_EVIDENCE').length;
  const nBenchEst = DATA_PORT.filter(r => r.tier === 'BIOMARKER_BENCHMARK_ONLY' && r.epi === 'ESTABLISHED_BENCHMARK').length;
  const nBenchCand = DATA_PORT.filter(r => r.tier === 'BIOMARKER_BENCHMARK_ONLY' && r.epi === 'CANDIDATE_BIOMARKER').length;
  const nProtoOnly = DATA_PORT.filter(r => r.tier === 'COMPANION_PROTOCOL_ONLY').length;
  const nDrop = DATA_PORT.filter(r => r.tier === 'DROPPED_FALSIFIED_EXCLUDED').length;
  const sliceDefs = [
    ['ALL', 'All', 'Show all candidates'],
    ['T12', nT1 ? `T1/2 (${nT12})` : `T2 (${nT12})`, 'Tier 2 Validation Gate leads'],
    ['WATCH', `T3 (${nT3})`, 'Tier 3 Exploratory Discovery'],
    ['PARK', `T4 (${nT4})`, 'Tier 4 Parked Watchlist'],
    ['BENCH', `Bench (${nBenchEst})`, 'Established clinical & pharmacodynamic benchmarks'],
    ['BIOM', `Biom (${nBenchCand})`, 'Pre-validation candidate CSF biomarkers'],
    ['PROTO', `Protocol (${nProtoOnly})`, 'Clinical PD companion protocol'],
    ['DROP', `Drop (${nDrop})`, 'Excluded regimens'],
  ];
  const sBar = document.getElementById('d-slice-bar');
  if(sBar){
    sBar.innerHTML = sliceDefs.map(([k, lbl, tip]) => {
      const on = dossierSlice === k;
      const cls = on ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)] font-semibold' : 'bg-[var(--background)] text-[var(--muted-foreground)] border-[var(--border)] hover:text-[var(--foreground)]';
      return `<button type="button" data-dossier-slice="${k}" aria-pressed="${on?'true':'false'}" title="${esc(tip)}" class="px-1.5 py-0.5 rounded border font-mono text-xs cursor-pointer ${cls}">${lbl}</button>`;
    }).join('');
  }
  const dLensSel = document.getElementById('d-lens');
  if(dLensSel && typeof DATA_LENSES !== 'undefined'){
    if(!dLensSel.options.length){
      dLensSel.innerHTML = DATA_LENSES.map(l => `<option value="${esc(l.k)}">${esc(l.lbl)}</option>`).join('');
    }
    dLensSel.value = dossierLens;
  }
  const dSearchQ = ((document.getElementById('d-search') || {}).value || '').trim();
  const dSearchLow = dSearchQ.toLowerCase();
  const SHORT_NAV_NAME = {'EALS-030':'SARM1','EALS-031':'Aldesleukin','EALS-001':'UNC13A','EALS-006':'KCNQ2','EALS-002':'STMN2','EALS-007':'IL1RL1 / sST2','EALS-015':'SCFD1 / G2E3','EALS-014':'CHMP7 / CHMP2B','EALS-018':'C1q (C1QA/B/C)','EALS-016':'FBXL5 / IRP2','EALS-020':'Apilimod','EALS-019':'Selective JAK1 / TYK2','EALS-026':'CuATSM','EALS-005':'TMS / SDTC PD','EALS-032':'Methylcobalamin','EALS-017':'CHIT1 / GPNMB','EALS-027':'Mycophenolate','EALS-029':'Lonafarnib'};
  const mkBtn = r => {
    const isPilot = Boolean(DATA_MONOGRAPHS[r.id]);
    const on = r.id === dossierId;
    const dotCol = r.tier==='TIER_1_ACTIONABLE_NOW' ? 'var(--success)'
      : ((r.tier==='TIER_2_FOCUSED_GATE_FIRST' || r.tier==='BIOMARKER_BENCHMARK_ONLY' || r.tier==='COMPANION_PROTOCOL_ONLY') ? 'var(--primary)'
      : (r.tier==='DROPPED_FALSIFIED_EXCLUDED' ? 'var(--error)' : (r.tier==='TIER_4_PARKED_INSUFFICIENT_EVIDENCE' ? 'var(--muted-foreground)' : 'var(--warning)')));
    const cls = on ? 'bg-[var(--content)] border-[var(--primary)] border-l-2 font-semibold text-[var(--foreground)]' : 'bg-[var(--background)] border-[var(--card-border)] hover:bg-[var(--content)]';
    const mq = dSearchQ ? matchCandidateQuery(r, dSearchQ, '') : {sub: ''};
    const subM = (dSearchLow && typeof DATA_SUB !== 'undefined') ? DATA_SUB.filter(sn => sn.par === r.id && !r.name.toLowerCase().includes(sn.gene.toLowerCase()) && (sn.id === mq.sub || (sn.gene+' '+sn.id+' '+sn.role).toLowerCase().includes(dSearchLow))).map(sn => sn.gene) : [];
    const baseShort = SHORT_NAV_NAME[r.id] || r.name.split('(')[0].trim();
    const shortLbl = baseShort + (subM.length ? ' (+' + subM.join(',') + ')' : '');
    const isTop = isDossierTopTier(r.tier);
    const tip = isTop
      ? `#${r.rk} ${r.name} (${r.id}) [${isPilot ? 'Full Monograph' : 'Triage Dossier'}]`
      : `${dossierTierBand(r.tier)} · Row #${r.rk} · ${r.name} (${r.id}) [${isPilot ? 'Full Monograph' : 'Triage Dossier'}]`;
    return `<button type="button" data-open-dossier="${esc(r.id)}" ${on?'aria-current="true"':''} title="${esc(tip)}" class="w-full text-left px-2 py-1 rounded border ${cls} flex items-center justify-between gap-1.5 text-xs cursor-pointer">
      <span class="min-w-0 flex items-center gap-1.5 pointer-events-none">
        <span class="w-1.5 h-1.5 rounded-full shrink-0" style="background:${dotCol}"></span>
        ${isTop ? `<span class="font-mono text-[var(--muted-foreground)] shrink-0">#${r.rk}</span>` : ''}
        <span class="font-medium truncate text-[var(--foreground)]">${esc(shortLbl)}</span>
      </span>
      <span class="shrink-0 flex items-center gap-1 pointer-events-none">
        <span class="font-mono text-xs text-[var(--muted-foreground)]">${esc(r.id)}</span>
        ${isPilot?'<span class="px-1 rounded bg-[var(--primary)] text-[var(--primary-foreground)] font-mono text-xs" title="Full Translational Monograph">M</span>':''}
      </span>
    </button>`;
  };
  const matched = getFilteredDossierList();
  const t1 = matched.filter(r => r.tier==='TIER_1_ACTIONABLE_NOW');
  const t2 = matched.filter(r => r.tier==='TIER_2_FOCUSED_GATE_FIRST');
  const t3 = matched.filter(r => r.tier==='TIER_3_EXPLORATORY_DISCOVERY');
  const t4 = matched.filter(r => r.tier==='TIER_4_PARKED_INSUFFICIENT_EVIDENCE');
  const bmEst = matched.filter(r => r.tier==='BIOMARKER_BENCHMARK_ONLY' && r.epi==='ESTABLISHED_BENCHMARK');
  const bmCand = matched.filter(r => r.tier==='BIOMARKER_BENCHMARK_ONLY' && r.epi==='CANDIDATE_BIOMARKER');
  const bmProto = matched.filter(r => r.tier==='COMPANION_PROTOCOL_ONLY');
  const dr = matched.filter(r => r.tier==='DROPPED_FALSIFIED_EXCLUDED');
  const totMatched = matched.length;
  const cntEl = document.getElementById('d-nav-count');
  if(cntEl) cntEl.textContent = `${totMatched} / ${DATA_PORT.length}`;
  let html = '';
  if(t1.length) html += `<div class="sticky top-0 z-10 bg-[var(--card)] text-[var(--success)] font-mono font-semibold text-xs py-0.5">T1 &middot; Actionable (${t1.length})</div>` + t1.map(mkBtn).join('');
  if(t2.length) html += `<div class="sticky top-0 z-10 bg-[var(--card)] text-[var(--primary)] font-mono font-semibold text-xs pt-1.5 pb-0.5">T2 &middot; Validation Gate (${t2.length})</div>` + t2.map(mkBtn).join('');
  if(t3.length) html += `<div class="sticky top-0 z-10 bg-[var(--card)] text-[var(--warning)] font-mono font-semibold text-xs pt-1.5 pb-0.5">T3 &middot; Discovery (${t3.length})</div>` + t3.map(mkBtn).join('');
  if(t4.length) html += `<div class="sticky top-0 z-10 bg-[var(--card)] text-[var(--muted-foreground)] font-mono font-semibold text-xs pt-1.5 pb-0.5">T4 &middot; Parked Watchlist (${t4.length})</div>` + t4.map(mkBtn).join('');
  if(bmEst.length) html += `<div class="sticky top-0 z-10 bg-[var(--card)] text-[var(--primary)] font-mono font-semibold text-xs pt-1.5 pb-0.5">Clinical Benchmarks (${bmEst.length})</div>` + bmEst.map(mkBtn).join('');
  if(bmCand.length) html += `<div class="sticky top-0 z-10 bg-[var(--card)] text-[var(--primary)] font-mono font-semibold text-xs pt-1.5 pb-0.5">Candidate Biomarkers (${bmCand.length})</div>` + bmCand.map(mkBtn).join('');
  if(bmProto.length) html += `<div class="sticky top-0 z-10 bg-[var(--card)] text-[var(--primary)] font-mono font-semibold text-xs pt-1.5 pb-0.5">Clinical PD Protocol (${bmProto.length})</div>` + bmProto.map(mkBtn).join('');
  if(dr.length) html += `<div class="sticky top-0 z-10 bg-[var(--card)] text-[var(--error)] font-mono font-semibold text-xs pt-1.5 pb-0.5">Excluded Regimens (${dr.length})</div>` + dr.map(mkBtn).join('');
  const nav = document.getElementById('d-nav');
  if(nav) nav.innerHTML = html || '<div class="text-[var(--muted-foreground)] text-xs py-2">No matching dossiers. <button type="button" data-reset-d-nav="1" class="text-[var(--link)] underline font-mono cursor-pointer">Show all</button></div>';
  const mobSel = document.getElementById('d-mobile-select');
  if(mobSel){
    if(!mobSel.options.length){
      const g1 = DATA_PORT.filter(r => r.tier==='TIER_1_ACTIONABLE_NOW');
      const g2 = DATA_PORT.filter(r => r.tier==='TIER_2_FOCUSED_GATE_FIRST');
      const g3 = DATA_PORT.filter(r => r.tier==='TIER_3_EXPLORATORY_DISCOVERY');
      const g4 = DATA_PORT.filter(r => r.tier==='TIER_4_PARKED_INSUFFICIENT_EVIDENCE');
      const gBEst = DATA_PORT.filter(r => r.tier==='BIOMARKER_BENCHMARK_ONLY' && r.epi==='ESTABLISHED_BENCHMARK');
      const gBCand = DATA_PORT.filter(r => r.tier==='BIOMARKER_BENCHMARK_ONLY' && r.epi==='CANDIDATE_BIOMARKER');
      const gBProto = DATA_PORT.filter(r => r.tier==='COMPANION_PROTOCOL_ONLY');
      const gD = DATA_PORT.filter(r => r.tier==='DROPPED_FALSIFIED_EXCLUDED');
      const mkOpt = r => {
        const mNm = SHORT_NAV_NAME[r.id] || r.name.split('(')[0].trim();
        const pfx = isDossierTopTier(r.tier) ? `#${r.rk} ` : '';
        return `<option value="${esc(r.id)}">${pfx}${esc(mNm)} \u00b7 ${esc(r.id)} ${DATA_MONOGRAPHS[r.id]?'[M]':'[D]'}</option>`;
      };
      mobSel.innerHTML = (g1.length ? `<optgroup label="Tier 1 · Actionable Leads (${g1.length})">${g1.map(mkOpt).join('')}</optgroup>` : '') + `<optgroup label="Tier 2 · Validation Gate (${g2.length})">${g2.map(mkOpt).join('')}</optgroup><optgroup label="Tier 3 · Exploratory Discovery (${g3.length})">${g3.map(mkOpt).join('')}</optgroup><optgroup label="Tier 4 · Parked Watchlist (${g4.length})">${g4.map(mkOpt).join('')}</optgroup><optgroup label="Clinical Benchmarks (${gBEst.length})">${gBEst.map(mkOpt).join('')}</optgroup><optgroup label="Candidate Biomarkers (${gBCand.length})">${gBCand.map(mkOpt).join('')}</optgroup><optgroup label="Clinical PD Protocol (${gBProto.length})">${gBProto.map(mkOpt).join('')}</optgroup><optgroup label="Dropped · Excluded Regimens (${gD.length})">${gD.map(mkOpt).join('')}</optgroup>`;
    }
    mobSel.value = dossierId;
  }
  if(typeof syncActiveTabHighlights === 'function' && typeof activeTab !== 'undefined' && activeTab === 'dossiers') syncActiveTabHighlights('dossiers');
}

function renderDossierMain(){
  renderDossierSidebar();
  if(typeof scrollRowInPane === 'function'){
    scrollRowInPane('d-nav', '[data-open-dossier="'+dossierId+'"]');
  } else {
    try {
      const nav = document.getElementById('d-nav');
      const actBtn = nav && nav.querySelector ? nav.querySelector('[data-open-dossier="'+dossierId+'"]') : null;
      if(actBtn && actBtn.scrollIntoView) actBtn.scrollIntoView({block:'nearest'});
    } catch(_e) {}
  }
  const box = document.getElementById('d-content');
  if(!box) return;
  const r = DATA_PORT.find(x=>x.id===dossierId) || DATA_PORT[0];
  const isFullExplorer = (typeof DATA_SUB !== 'undefined');
  const filtList = isFullExplorer ? getFilteredDossierList() : [];
  const navPool = (isFullExplorer && filtList.length >= 2 && filtList.some(x=>x.id===r.id)) ? filtList : DATA_PORT;
  const poolIdx = navPool.findIndex(x=>x.id===r.id);
  const pIdx = MONOGRAPH_ORDER.indexOf(r.id);
  const prevId = (!isFullExplorer && pIdx >= 0) ? MONOGRAPH_ORDER[(pIdx - 1 + MONOGRAPH_ORDER.length) % MONOGRAPH_ORDER.length] : navPool[(poolIdx - 1 + navPool.length) % navPool.length].id;
  const nextId = (!isFullExplorer && pIdx >= 0) ? MONOGRAPH_ORDER[(pIdx + 1) % MONOGRAPH_ORDER.length] : navPool[(poolIdx + 1) % navPool.length].id;
  const prevObj = DATA_PORT.find(x=>x.id===prevId) || r;
  const nextObj = DATA_PORT.find(x=>x.id===nextId) || r;
  const _chipTag = o => isDossierTopTier(o.tier) ? (o.rkt ? `=${o.rkc}` : `#${o.rk}`) : (o.tier==='TIER_3_EXPLORATORY_DISCOVERY' ? 'T3 ·' : (o.tier==='TIER_4_PARKED_INSUFFICIENT_EVIDENCE' ? 'T4 ·' : (o.tier==='COMPANION_PROTOCOL_ONLY' ? 'PD ·' : (o.tier==='BIOMARKER_BENCHMARK_ONLY' ? 'BM ·' : 'EX ·'))));
  const prevLbl = `${_chipTag(prevObj)} ${prevObj.sym || prevObj.id}`;
  const nextLbl = `${_chipTag(nextObj)} ${nextObj.sym || nextObj.id}`;
  const mp = document.getElementById('d-mobile-prev'), mn = document.getElementById('d-mobile-next');
  if(mp){
    mp.setAttribute('data-open-dossier', prevId);
    mp.textContent = '\u2190';
    mp.setAttribute('title', 'Previous: ' + prevLbl);
    mp.setAttribute('aria-label', 'Prev ' + prevLbl);
  }
  if(mn){
    mn.setAttribute('data-open-dossier', nextId);
    mn.textContent = '\u2192';
    mn.setAttribute('title', 'Next: ' + nextLbl);
    mn.setAttribute('aria-label', 'Next ' + nextLbl);
  }
  const secH = isFullExplorer ? 'h3' : 'h2';

  const w = DATA_MONOGRAPHS[r.id];
  const s = (typeof DATA_SUM !== 'undefined' && DATA_SUM[r.id]) ? DATA_SUM[r.id] : null;
  const candUpds = (isFullExplorer && typeof DATA_UPDATES !== 'undefined') ? DATA_UPDATES.filter(u => u.ids.includes(r.id) || u.ids.some(x => x.startsWith(r.id + '.'))) : [];
  const standUpdCnt = (!isFullExplorer && typeof DATA_UPDATES_COUNT !== 'undefined' && DATA_UPDATES_COUNT[r.id]) ? Number(DATA_UPDATES_COUNT[r.id]) : 0;
  const updPill = candUpds.length
    ? `<button type="button" data-jump-updates="${esc(r.id)}" class="px-2.5 py-1 rounded border border-[var(--primary)] text-[var(--primary)] font-mono text-xs cursor-pointer" title="View living research updates and revisions for ${esc(r.id)}">&#8634; ${candUpds.length} Update${candUpds.length>1?'s':''} &rarr;</button>`
    : ((!isFullExplorer && typeof location !== 'undefined' && location.protocol !== 'about:')
      ? `<a href="../CARBON_ALS_INTERACTIVE_EXPLORER.html#updates/${esc(r.id)}" class="px-2.5 py-1 rounded border border-[var(--primary)] text-[var(--primary)] font-mono text-xs" title="View living research updates for ${esc(r.id)}">${standUpdCnt > 0 ? `&#8634; ${standUpdCnt} Update${standUpdCnt>1?'s':''} &nearr;` : '&#8634; Living Log &nearr;'}</a>`
      : '');
  const candTrials = (isFullExplorer && typeof getAllTrials === 'function') ? getAllTrials().filter(t => t.eals && t.eals !== 'NONE' && t.eals.split(';').includes(r.id)) : [];
  const trialsPill = candTrials.length
    ? `<button type="button" data-open-trials="${esc(r.id)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs cursor-pointer" title="Inspect ${candTrials.length} linked clinical trial${candTrials.length>1?'s':''} in Tab 4 (Clinical Trials)">Trials (${candTrials.length}) &rarr;</button>`
    : ((!isFullExplorer && typeof location !== 'undefined' && location.protocol !== 'about:' && r.crowd && !r.crowd.startsWith('N/A'))
      ? `<a href="../CARBON_ALS_INTERACTIVE_EXPLORER.html#trials/${esc(r.id)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs" title="Inspect clinical trials for ${esc(r.id)} in Explorer">Clinical Trials &nearr;</a>`
      : '');
  const evRows = DATA_EV[r.id] || [];
  const evFilterBtn = isFullExplorer
    ? `<button type="button" data-jump-rep-cand="${esc(r.id)}" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs cursor-pointer">Filter All ${evRows.length} in Replication &rarr;</button>`
    : '';
  const evTable = evRows.length ? `<div id="sec-ledger" tabindex="-1" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-2">
    <div class="flex items-center justify-between gap-2 flex-wrap">
      <${secH} class="text-sm font-semibold">Primary Evidence &amp; Reproducibility Table (${evRows.length} Verified Records)</${secH}>
      <div class="flex items-center gap-2 flex-wrap"><span class="font-mono text-xs text-[var(--muted-foreground)]">Linked Scripts &amp; SHA-256 Checksums &middot; Study-Type Categories</span>${evFilterBtn}</div>
    </div>
    <div class="prose-body text-xs text-[var(--muted-foreground)] font-mono leading-relaxed pb-1 border-b border-[var(--card-border)]">
      <strong class="text-[var(--foreground)]">Study Categories:</strong> <span class="text-[var(--success)]">Human RCT / Genetics</span> = Powered Phase 2&ndash;3 RCT or Human ALS Genetics &middot; <span class="text-[var(--primary)]">Human Cohort / PK-PD</span> = Human Tissue/CSF Cohort (N&ge;15) or Clinical PK-PD &middot; <span class="text-[var(--warning)]">In Vitro / 3D or Small-N</span> = Cellular Assay, 3D Structure, or N&lt;15 &middot; <span>Model / Heuristic Prior</span> = Biophysical or Cis-Scan Simulation.
    </div>
    <div tabindex="0" role="region" aria-label="Primary Evidence and Reproducibility table" class="tbl-region overflow-x-auto"><table class="w-full text-left border-collapse text-xs">
      <caption class="sr-only">Primary Evidence and Reproducibility Records for ${esc(r.name)}</caption>
      <thead><tr class="border-b border-[var(--border)] text-[var(--muted-foreground)]">
        <th scope="col" class="py-1.5 px-2">Primary Source &amp; Accessions</th><th scope="col" class="py-1.5 px-2">Evidence Basis &amp; Study Category</th>
        <th scope="col" class="py-1.5 px-2">Cohort &amp; Case/Control N</th><th scope="col" class="py-1.5 px-2">Assay &amp; Adjusted Contrast</th>
        <th scope="col" class="py-1.5 px-2">Effect Estimate</th><th scope="col" class="py-1.5 px-2">p / Adjusted FDR</th>
      </tr></thead>
      <tbody class="divide-y divide-[var(--card-border)]">${evRows.map(e=>{
        const gCtx = e.gene || r.id;
        const gPill = e.gene ? `<span class="inline-block px-1.5 py-0.5 rounded bg-[var(--background)] border border-[var(--primary)] text-[var(--primary)] font-mono font-bold mr-1.5">${esc(e.gene)}</span>` : '';
        const rolePill = e.role ? `<span class="px-1.5 py-0.5 rounded border border-[var(--border)] text-[var(--muted-foreground)] font-mono text-xs whitespace-nowrap">${esc(e.role)}</span>` : '';
        const nLine = e.n ? `<div class="font-mono font-semibold text-[var(--foreground)] mt-0.5">n=${esc(e.n)}${e.nsub?` <span class="font-normal text-[var(--muted-foreground)]">(${esc(e.nsub)})</span>`:''}</div>`
          : (e.nsub ? `<div class="font-mono text-[var(--muted-foreground)] mt-0.5">${esc(e.nsub)}</div>` : '');
        const provTip = `Provenance: ${esc(e.eid)} · ${esc(e.run)}${e.sha64 ? ' · sha256:' + esc(e.sha64) : (e.sha ? ' · sha256:' + esc(e.sha) : '')}`;
        const repHref = '../CARBON_ALS_INTERACTIVE_EXPLORER.html#replication' + (e.run ? '/' + encodeURIComponent(e.run) : '');
        const runChip = e.run
          ? (isFullExplorer
            ? `<button type="button" data-open-rep-run="${esc(e.run)}" class="inline-block text-[var(--link)] hover:underline font-mono text-xs cursor-pointer" title="${provTip}">Verify in Replication &rarr;</button>`
            : (location.protocol !== 'about:' ? `<a href="${repHref}" class="inline-block text-[var(--link)] hover:underline font-mono text-xs" title="${provTip}">Verify in Replication Workbench &rarr;</a>` : ''))
          : '';
        const shaChip = (isFullExplorer && e.sha64) ? ` &middot; <button type="button" data-copy-sha="${esc(e.sha64)}" class="text-[var(--muted-foreground)] hover:text-[var(--foreground)] font-mono text-xs cursor-pointer" title="Click to copy 64-char SHA-256: ${esc(e.sha64)}">Copy SHA</button>` : '';
        return `<tr class="align-top" title="${provTip}">
          <td class="py-2 px-2"><div class="font-semibold text-[var(--foreground)]">${esc(e.src)}</div>${e.accs?`<div class="font-mono text-xs mt-0.5">${escLink(e.accs, gCtx)}</div>`:''}</td>
          <td class="py-2 px-2"><div class="text-[var(--foreground)] mb-1">${esc(e.basis)}</div><div class="flex items-center gap-1 flex-wrap">${certBadge(e.cert)}${rolePill}</div>${runChip?`<div class="font-mono text-xs text-[var(--muted-foreground)] mt-0.5">${runChip}${shaChip}</div>`:''}</td>
          <td class="py-2 px-2"><div>${escLink(e.coh, gCtx)}</div>${nLine}</td>
          <td class="py-2 px-2 text-[var(--muted-foreground)]">${gPill}${escLink(e.con, gCtx)}</td>
          <td class="py-2 px-2 font-mono">${escLink(e.est, gCtx)}</td>
          <td class="py-2 px-2 font-mono whitespace-nowrap">${esc(e.pf || 'N/A')}</td>
        </tr>`;
      }).join('')}</tbody>
    </table></div></div>` : '';

  const hasSubPanel = isFullExplorer && DATA_SUB.some(x => x.par === r.id);
  const hasNygcPanel = (typeof DATA_NYGC !== 'undefined' && typeof NYGC_GENE_TO_ID !== 'undefined' && Object.values(NYGC_GENE_TO_ID).includes(r.id));
  const hasCisPanel = (typeof DATA_CIS !== 'undefined' && DATA_CIS.some(c => c.pid === r.id || c.sc === r.id));
  const jumpSecs = w
    ? [['sec-overview', 'Overview'], ['sec-cascade', 'Mechanism'], ['sec-evidence-viz', 'Evidence'], ['sec-5r-target', '01 Target'], ['sec-5r-tissue', '02 Tissue'], ['sec-safety', '03 Safety'], ['sec-5r-modality', '04 Modality'], ['sec-5r-patient', '05 Patient']]
    : [['sec-overview', 'Hypothesis & Verdict'], ['sec-procon', r.dec === 'DROP' ? 'Signal vs. Negative' : 'Evidence Pro / Con']];
  if(hasCisPanel) jumpSecs.push(['sec-cis', 'Splice Windows']);
  if(hasSubPanel) jumpSecs.push(['sec-subunits', 'Subunit & Selectivity']);
  if(hasNygcPanel) jumpSecs.push(['sec-nygc', 'NYGC 3-Region RNA']);
  if(evRows.length) jumpSecs.push(['sec-ledger', w ? `Sources (${evRows.length})` : `Primary Evidence (${evRows.length})`]);
  const fromPortBtn = (isFullExplorer && typeof dossierFromPortfolio !== 'undefined' && dossierFromPortfolio)
    ? `<button type="button" data-return-portfolio="${esc(r.id)}" class="px-2.5 py-1 rounded border border-[var(--primary)] text-[var(--primary)] font-mono font-semibold text-xs cursor-pointer">&larr; Triage Table</button>`
    : '';
  const secJumpBar = `<nav aria-label="Report sections" class="sec-toc flex items-center gap-1 text-xs font-mono">
    <span class="text-[var(--muted-foreground)] mr-0.5 shrink-0">Sections:</span>${jumpSecs.map(([sid, slbl]) => `<a href="#${sid}" data-scroll-sec="${sid}" class="cursor-pointer">${esc(slbl)}</a>`).join('')}
  </nav>`;

  if(!w){
    const isDrop = r.dec === 'DROP';
    const isBench = r.dec === 'RECLASSIFY_BENCHMARK_OR_BIOMARKER';
    const vCol = isDrop ? 'border-l-[var(--error)]' : (isBench ? 'border-l-[var(--primary)]' : 'border-l-[var(--warning)]');
    const vTxt = isDrop ? `text-[var(--error)]` : (isBench ? `text-[var(--primary)]` : `text-[var(--warning)]`);
    const benchHdr = (r.id==='EALS-013'||r.id==='EALS-032') ? 'ADJUDICATION RATIONALE: APPROVED SOC &amp; ASSAY BENCHMARK'
      : (r.id==='EALS-003' ? 'ADJUDICATION RATIONALE: WITHDRAWN HUMAN KV7 PD REFERENCE'
      : (r.id==='EALS-017' ? 'ADJUDICATION RATIONALE: CANDIDATE CLINICAL-CSF STAGING &amp; PD PANEL'
      : 'ADJUDICATION RATIONALE: CANDIDATE CSF MARKER (PRE-VALIDATION)'));
    const vHdr = isDrop ? `ADJUDICATION RATIONALE: DROP &middot; ${esc(humanizeEnum(r.epi)).toUpperCase()}`
      : (isBench ? benchHdr : (r.tier === 'TIER_4_PARKED_INSUFFICIENT_EVIDENCE' ? 'ADJUDICATION RATIONALE: KEEP &middot; EXPLORATORY &middot; TIER 4 PARKED WATCHLIST (UNTESTED &ne; FALSIFIED)' : 'ADJUDICATION RATIONALE: KEEP &middot; EXPLORATORY (UNTESTED &ne; FALSIFIED)'));
    const dropNoteTxt = r.epi === 'DEPRIORITIZED_TESTED_REGIMEN'
      ? 'Tested regimen deprioritized based on negative biomarker, combination, or sensitivity outcomes and exposure margins (distinct from target falsification).'
      : 'Deprioritized strictly for the tested regimen based on clinical trial futility, CNS exposure/safety limits, or assay confounding.';
    const hCell = isDrop
      ? `<div class="text-[var(--muted-foreground)] font-mono">Basis for Exclusion</div><div class="font-semibold text-[var(--error)] mt-0.5">${esc(humanizeEnum(r.epi))}</div><div class="text-[var(--muted-foreground)] mt-0.5 leading-relaxed">${dropNoteTxt}</div>`
      : `<div class="text-[var(--muted-foreground)] font-mono">Open Validation Steps (${r.hcnt})</div><div class="flex flex-wrap gap-1 mt-1">${r.hurdles && r.hurdles !== 'NONE' ? r.hurdles.split(';').map(h=>`<span class="px-1.5 py-0.5 rounded border border-[var(--border)] text-xs leading-normal">${esc(formatHurdle(h))}</span>`).join('') : '<span class="text-[var(--muted-foreground)]">None (Reference / Biomarker)</span>'}</div>`;
    const wsPill = whitespaceBadge(r.ws);
    const crowdPill = [wsPill, (r.crowd && !r.crowd.startsWith('N/A')) ? `<span class="px-2 py-0.5 rounded border border-[var(--border)] font-mono text-xs text-[var(--muted-foreground)]">${escLink(r.crowd, r.id)}</span>` : ''].filter(Boolean).join(' ');
    const sumPriorLine = (r.prior && r.prior !== 'NONE')
      ? `<div class="mt-1 leading-relaxed"><span class="px-1 rounded border border-[var(--warning)] text-[var(--warning)] font-mono">&#9671; Modeled Estimate</span> <span class="text-[var(--muted-foreground)]">${esc(formatPrior(r.prior))}</span></div>`
      : `<div class="mt-1 leading-relaxed"><span class="px-1 rounded border border-[var(--success)] text-[var(--success)] font-mono">&#9679; Empirical Data</span> <span class="text-[var(--muted-foreground)]">${esc(formatPrior(r.prior))}</span></div>`;
    const gPills = genePortalPills(r.id);
    const rightCol = isDrop
      ? `<div class="p-3.5 rounded-lg border border-[var(--card-border)] bg-[var(--background)] border-l-4 border-l-[var(--error)] space-y-2 text-xs">
          <div class="font-mono font-bold text-[var(--error)]">&#10005; NEGATIVE CLINICAL OR PHARMACOKINETIC EVIDENCE</div>
          ${formatProseParas(s ? s.disproves : humanizeEnum(r.epi), r.id, 'space-y-2')}
        </div>`
      : `<div class="p-3.5 rounded-lg border border-[var(--card-border)] bg-[var(--background)] border-l-4 border-l-[var(--warning)] space-y-2 text-xs">
          <div class="font-mono font-bold text-[var(--warning)]">&#9651; TRANSLATIONAL CAVEATS &amp; NEXT DISCRIMINATING TEST</div>
          ${formatProseParas(s ? s.disproves : '', r.id, 'space-y-2')}
          <div class="pt-2 mt-2 border-t border-[var(--card-border)] leading-relaxed"><strong class="font-mono text-[var(--foreground)]">Discriminating Next Test:</strong> ${formatNextTest(r.nxt, r.id)}</div>
        </div>`;
    const RELATED_TRIAGE = {'EALS-056':['EALS-022','EALS-057'],'EALS-057':['EALS-056','EALS-022'],'EALS-058':['EALS-053','EALS-019','EALS-034'],'EALS-059':['EALS-006','EALS-003','EALS-005'],'EALS-060':['EALS-001','EALS-002','EALS-061','EALS-055'],'EALS-061':['EALS-001','EALS-002','EALS-060'],'EALS-062':['EALS-020','EALS-058','EALS-001'],'EALS-018':['EALS-047','EALS-024','EALS-053'],'EALS-047':['EALS-018','EALS-024'],'EALS-022':['EALS-056','EALS-009'],'EALS-009':['EALS-022','EALS-034'],'EALS-033':['EALS-049'],'EALS-049':['EALS-033'],'EALS-054':['EALS-030','EALS-002'],'EALS-053':['EALS-058','EALS-019','EALS-018'],'EALS-055':['EALS-001','EALS-002']};
    const relIds = RELATED_TRIAGE[r.id] || [];
    const relBar = relIds.length
      ? `<div class="flex flex-wrap items-center gap-1.5 text-xs"><span class="text-[var(--muted-foreground)]">Related:</span>${relIds.map(x=>{const rp=DATA_PORT.find(q=>q.id===x); const rShort=rp?(rp.sym || rp.name.split(/[\\s(/]/)[0]):x; const rPfx=rp?(_chipTag(rp)+' '):''; const rTip=rp?`${_chipTag(rp)} ${rp.name} (${rp.id})`:x; return `<button type="button" data-open-dossier="${esc(x)}" title="${esc(rTip)}" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-[var(--link)] cursor-pointer">${esc(rPfx)}${esc(rShort)} &middot; ${esc(x)} &rarr;</button>`;}).join('')}</div>`
      : '';
    const tv = (s && s.triage_v2) ? s.triage_v2 : null;
    if(tv){
      const renderTvBullets = (items, isWarn) => `<ul class="prose-body list-disc pl-4 space-y-2 text-xs text-[var(--foreground)] leading-relaxed">${items.map(([hd, bd]) => `<li class="break-words"><strong class="font-semibold ${isWarn ? 'text-[var(--foreground)]' : 'text-[var(--foreground)]'}">${esc(hd)}:</strong> ${escLink(bd, r.id)}</li>`).join('')}</ul>`;
      const tvAuditParts = [
        ['Full Biological Hypothesis', s.hyp || ''],
        ['Full Adjudication Rationale', s.verdict || ''],
        [isDrop ? 'Full Originating Signal' : 'Full Supporting Evidence', s.proves || ''],
        [isDrop ? 'Full Negative Evidence' : 'Full Translational Caveats', s.disproves || ''],
      ].filter(([, txt]) => txt && String(txt).trim());
      if(!isDrop && r.nxt && r.nxt !== 'NONE' && !r.nxt.startsWith('NONE_')){
        tvAuditParts.push(['Full Discriminating Next-Step Protocol', r.nxt]);
      }
      const tvRefCnt = countRefsInAudit(tvAuditParts);
      const tvRefPill = tvRefCnt ? `<span class="font-mono text-[var(--muted-foreground)]">(${tvRefCnt} ref${tvRefCnt === 1 ? '' : 's'})</span>` : '';
      const hurdlePills = isDrop
        ? `<span class="px-1.5 py-0.5 rounded border border-[var(--error)] bg-[var(--background)] text-[var(--error)] font-mono text-xs">${esc(humanizeEnum(r.epi))}</span>`
        : (r.hurdles && r.hurdles !== 'NONE'
          ? r.hurdles.split(';').filter(Boolean).map(h => `<span class="px-1.5 py-0.5 rounded border border-[var(--border)] bg-[var(--background)] text-xs leading-normal">${esc(formatHurdle(h))}</span>`).join('')
          : '<span class="text-[var(--muted-foreground)] text-xs">None (Reference / Biomarker)</span>');
      const nextCalloutHtml = (!isDrop && tv.next_short)
        ? `<div class="pt-2.5 mt-2.5 border-t border-[var(--card-border)]"><div class="font-mono font-bold text-xs text-[var(--foreground)] mb-1">Discriminating Next Test</div><p class="prose-body text-xs text-[var(--foreground)] leading-relaxed">${escLink(tv.next_short, r.id)}</p></div>`
        : '';
      box.innerHTML = `${secJumpBar}<div id="sec-overview" tabindex="-1" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-3.5">
        <div class="flex items-start justify-between gap-2 flex-wrap border-b border-[var(--card-border)] pb-2.5">
          <div class="min-w-0">
            <div class="flex items-center gap-1.5 flex-wrap"><span class="px-2 py-0.5 rounded bg-[var(--background)] border border-[var(--border)] font-mono font-bold text-xs" title="${isDossierTopTier(r.tier) ? `Translational Priority Rank #${r.rk}/${DATA_PORT.length} · Evidence #${r.brk}/${DATA_PORT.length}` : `${esc(dossierTierBand(r.tier))} deterministic row #${r.rk}/${DATA_PORT.length} (sorted by validation steps, evidence basis, and accession ID; not a probability rank) · Evidence #${r.brk}/${DATA_PORT.length}`}">${isDossierTopTier(r.tier) ? `Priority #${r.rk}/${DATA_PORT.length} (Evidence #${r.brk})` : `${esc(dossierTierBand(r.tier))} &middot; Row #${r.rk}/${DATA_PORT.length} (Evid #${r.brk})`} &middot; ${esc(r.id)}</span> ${decBadge(r.dec, r.id, r.epi)} <span class="hidden sm:inline-block px-2 py-0.5 rounded border border-[var(--border)] font-medium text-xs">${esc(humanizeEnum(r.tier))}</span> <span class="hidden sm:inline-block px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--background)] text-[var(--muted-foreground)] font-mono text-xs">Structured Triage Dossier</span> ${crowdPill}</div>
            <${isFullExplorer?'h2':'h1'} class="text-base font-bold mt-1.5 break-words">${esc(r.name)}: <span class="font-normal text-[var(--muted-foreground)]">${escLink(tv.sub_short || (s ? s.sub : humanizeEnum(r.sub)), r.id)}</span></${isFullExplorer?'h2':'h1'}>
            <div class="text-xs font-mono text-[var(--muted-foreground)] mt-0.5">${!isDrop && r.trl !== 'PROTOCOL_COMPANION_NA' ? esc(humanizeEnum(r.trl)) + ' &middot; ' : ''}${esc(humanizeEnum(r.basis))}${gPills?' &middot; '+gPills:''}</div>
          </div>
          <div class="flex items-center gap-1.5 flex-wrap min-w-0">
            ${fromPortBtn}
            ${trialsPill}
            ${updPill}
            ${isFullExplorer ? `<button type="button" data-jump-rep-cand="${esc(r.id)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs cursor-pointer">Verify in Replication &rarr;</button>` : ''}
            <button type="button" data-toggle-5r-all="1" aria-expanded="false" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] bg-[var(--background)] font-mono text-xs text-[var(--link)] cursor-pointer">Expand all technical notes</button>
            <button type="button" data-open-dossier="${prevId}" class="inline-block px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs cursor-pointer" title="Previous candidate ([ key)">&larr; ${esc(prevLbl)}</button>
            <button type="button" data-open-dossier="${nextId}" class="inline-block px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs cursor-pointer" title="Next candidate (] key)">${esc(nextLbl)} &rarr;</button>
          </div>
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] border-l-4 ${vCol} space-y-2">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div class="font-mono font-bold text-xs ${vTxt}">${vHdr}</div>
            ${r5StatusBadge(tv.status, tv.tone)}
          </div>
          <p class="prose-body text-xs font-medium text-[var(--foreground)] leading-relaxed">${escLink(tv.bluf, r.id)}</p>
          <p class="prose-body text-xs text-[var(--muted-foreground)] leading-relaxed pt-1 border-t border-[var(--card-border)]"><strong class="font-semibold text-[var(--foreground)]">Premise:</strong> ${escLink(tv.hyp_short, r.id)}</p>
        </div>
        <div class="cq-4 gap-2">
          ${tv.kpis.map(([kl, kv]) => `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] leading-normal"><div class="text-[var(--muted-foreground)] font-mono text-xs">${esc(kl)}</div><div class="kpi-val font-semibold text-[var(--foreground)] mt-0.5 break-words">${escLink(kv, r.id)}</div></div>`).join('')}
        </div>
        <div class="p-3 rounded-lg bg-[var(--background)] border border-[var(--card-border)] space-y-2 text-xs">
          <div class="cq-3 gap-2">
            <div><span class="font-mono text-[var(--muted-foreground)]">Modality:</span> <span class="font-medium text-[var(--foreground)]">${escLink(tv.mod_short || formatModality(r.mod), r.id)}</span></div>
            <div><span class="font-mono text-[var(--muted-foreground)]">Causal Role:</span> <span class="font-medium text-[var(--foreground)]">${esc(s ? s.causal : humanizeEnum(r.epi))}</span></div>
            <div><span class="font-mono text-[var(--muted-foreground)]">Validation Gate:</span> <span class="font-mono text-[var(--foreground)]">${esc(humanizeEnum(r.gate))}</span>${sumPriorLine}</div>
          </div>
          <div class="flex flex-wrap items-center gap-1.5 pt-1.5 border-t border-[var(--card-border)]">
            <span class="font-mono text-[var(--muted-foreground)]">${isDrop ? 'Exclusion Basis:' : `Open Validation Steps (${r.hcnt}):`}</span>
            ${hurdlePills}
          </div>
        </div>
        <div id="sec-procon" tabindex="-1" class="space-y-3">
          <div class="p-3.5 rounded-lg border border-[var(--card-border)] bg-[var(--background)] border-l-4 ${isDrop ? 'border-l-[var(--muted-foreground)]' : 'border-l-[var(--success)]'} space-y-2">
            <div class="font-mono font-bold text-xs ${isDrop ? 'text-[var(--muted-foreground)]' : 'text-[var(--success)]'}">${isDrop ? 'ORIGINATING DISCOVERY / PRECLINICAL SIGNAL' : '&#10003; SUPPORTING HUMAN &amp; PRECLINICAL EVIDENCE'}</div>
            ${renderTvBullets(tv.proves_bullets, false)}
          </div>
          <div class="p-3.5 rounded-lg border border-[var(--card-border)] bg-[var(--background)] border-l-4 ${isDrop ? 'border-l-[var(--error)]' : 'border-l-[var(--warning)]'} space-y-2">
            <div class="font-mono font-bold text-xs ${isDrop ? 'text-[var(--error)]' : 'text-[var(--warning)]'}">${isDrop ? '&#10005; NEGATIVE CLINICAL OR PHARMACOKINETIC EVIDENCE' : '&#9651; TRANSLATIONAL CAVEATS &amp; RISKS'}</div>
            ${renderTvBullets(tv.disproves_bullets, true)}
            ${nextCalloutHtml}
          </div>
        </div>
        <details class="audit-drawer rounded-lg bg-[var(--background)] border border-[var(--card-border)] p-3">
          <summary class="audit-sum text-xs select-none"><span class="audit-tri" aria-hidden="true"></span><span class="font-mono font-semibold text-[var(--foreground)]">Technical Breakdown, Cohort Statistics &amp; Full Audit Notes</span>${tvRefPill}</summary>
          <div class="pt-2.5 mt-2.5 border-t border-[var(--card-border)] space-y-3">
            ${tvAuditParts.map(([lbl, txt]) => `<div class="prose-body space-y-1"><div class="font-mono font-semibold text-xs text-[var(--foreground)]">${esc(lbl)}</div>${lbl === 'Full Discriminating Next-Step Protocol' ? `<div class="text-xs text-[var(--muted-foreground)] leading-relaxed">${formatNextTest(txt, r.id)}</div>` : formatProseParas(txt, r.id, 'space-y-1.5', 'text-[var(--muted-foreground)]')}</div>`).join('')}
          </div>
        </details>
        ${relBar}
      </div>${renderSummaryDomainPanels(r)}${evTable}
      <div class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3 flex flex-wrap items-center justify-between gap-2 text-xs font-mono">
        <button type="button" data-open-dossier="${prevId}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] cursor-pointer">&larr; ${esc(prevLbl)}</button>
        <button type="button" data-back-to-top="1" class="px-3 py-1 rounded bg-[var(--background)] border border-[var(--primary)] text-[var(--primary)] font-semibold cursor-pointer">&uarr; Back to Top of Page</button>
        <button type="button" data-open-dossier="${nextId}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] cursor-pointer">${esc(nextLbl)} &rarr;</button>
      </div>`;
      bindR5ControlsOnce();
      syncR5ToggleButton();
      initDossierScrollspy();
      return;
    }
    box.innerHTML = `${secJumpBar}<div id="sec-overview" tabindex="-1" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-3">
      <div class="flex items-start justify-between gap-2 flex-wrap border-b border-[var(--card-border)] pb-2.5">
        <div class="min-w-0">
          <div class="flex items-center gap-2 flex-wrap"><span class="px-2 py-0.5 rounded bg-[var(--background)] border border-[var(--border)] font-mono font-bold text-xs" title="${isDossierTopTier(r.tier) ? `Translational Priority Rank #${r.rk}/${DATA_PORT.length} · Evidence #${r.brk}/${DATA_PORT.length}` : `${esc(dossierTierBand(r.tier))} deterministic row #${r.rk}/${DATA_PORT.length} (sorted by validation steps, evidence basis, and accession ID; not a probability rank) · Evidence #${r.brk}/${DATA_PORT.length}`}">${isDossierTopTier(r.tier) ? `Priority #${r.rk}/${DATA_PORT.length} (Evidence #${r.brk})` : `${esc(dossierTierBand(r.tier))} &middot; Row #${r.rk}/${DATA_PORT.length} (Evid #${r.brk})`} &middot; ${esc(r.id)}</span> ${decBadge(r.dec, r.id, r.epi)} <span class="px-2 py-0.5 rounded border border-[var(--border)] font-medium text-xs">${esc(humanizeEnum(r.tier))}</span> <span class="px-2 py-0.5 rounded border border-[var(--border)] bg-[var(--background)] text-[var(--muted-foreground)] font-mono text-xs">Structured Triage Dossier</span> ${crowdPill}</div>
          <${isFullExplorer?'h2':'h1'} class="text-base font-bold mt-1.5 break-words">${esc(r.name)}: <span class="font-normal text-[var(--muted-foreground)]">${escLink(s ? s.sub : humanizeEnum(r.sub), r.id)}</span></${isFullExplorer?'h2':'h1'}>
          <div class="text-xs font-mono text-[var(--muted-foreground)] mt-0.5">${!isDrop && r.trl !== 'PROTOCOL_COMPANION_NA' ? esc(humanizeEnum(r.trl)) + ' &middot; ' : ''}${esc(humanizeEnum(r.basis))}${gPills?' &middot; '+gPills:''}</div>
        </div>
        <div class="flex items-center gap-1.5 flex-wrap min-w-0">
          ${fromPortBtn}
          ${trialsPill}
          ${updPill}
          ${isFullExplorer ? `<button type="button" data-jump-rep-cand="${esc(r.id)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs cursor-pointer">Verify in Replication &rarr;</button>` : ''}
          <button type="button" data-open-dossier="${prevId}" class="inline-block px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs cursor-pointer" title="Previous candidate ([ key)">&larr; ${esc(prevLbl)}</button>
          <button type="button" data-open-dossier="${nextId}" class="inline-block px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs cursor-pointer" title="Next candidate (] key)">${esc(nextLbl)} &rarr;</button>
        </div>
      </div>
      ${renderEdgeRibbon(s, r.id)}
      <div class="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs">
        <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] border-l-4 border-l-[var(--primary)] space-y-2">
          <div class="font-mono font-bold text-[var(--primary)]">CANDIDATE &amp; BIOLOGICAL HYPOTHESIS</div>
          ${formatProseParas(s ? s.hyp : '', r.id, 'space-y-2')}
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] border-l-4 ${vCol} space-y-2">
          <div class="font-mono font-bold ${vTxt}">${vHdr}</div>
          ${formatProseParas(s ? s.verdict : '', r.id, 'space-y-2')}
        </div>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-2.5 text-xs">
        <div class="p-3 rounded border border-[var(--card-border)] bg-[var(--background)] space-y-1 leading-normal"><div class="text-[var(--muted-foreground)] font-mono">Therapeutic Modality</div><div class="font-medium leading-relaxed">${escLink(formatModality(r.mod), r.id)}</div></div>
        <div class="p-3 rounded border border-[var(--card-border)] bg-[var(--background)] space-y-1 leading-normal"><div class="text-[var(--muted-foreground)] font-mono">Causal Role &amp; Directionality</div><div class="font-medium leading-relaxed">${esc(s ? s.causal : humanizeEnum(r.epi))}</div><div class="text-[var(--muted-foreground)]">${esc(humanizeEnum(r.sub))} &middot; ${trackLabel(r.trk)}</div></div>
        <div class="p-3 rounded border border-[var(--card-border)] bg-[var(--background)] space-y-1 leading-normal"><div class="text-[var(--muted-foreground)] font-mono">Next Validation &amp; Basis</div><div class="font-mono">${esc(humanizeEnum(r.gate))}</div>${sumPriorLine}</div>
        <div class="p-3 rounded border border-[var(--card-border)] bg-[var(--background)] space-y-1 leading-normal">${hCell}</div>
      </div>
      <div id="sec-procon" tabindex="-1" class="grid grid-cols-1 md:grid-cols-2 gap-3">
        <div class="p-3.5 rounded-lg border border-[var(--card-border)] bg-[var(--background)] border-l-4 ${isDrop?'border-l-[var(--muted-foreground)]':'border-l-[var(--success)]'} space-y-2 text-xs">
          <div class="font-mono font-bold ${isDrop?'text-[var(--muted-foreground)]':'text-[var(--success)]'}">${isDrop?'ORIGINATING DISCOVERY / PRECLINICAL SIGNAL':'&#10003; SUPPORTING HUMAN &amp; PRECLINICAL EVIDENCE'}</div>
          ${formatProseParas(s ? s.proves : '', r.id, 'space-y-2')}
        </div>
        ${rightCol}
      </div>
      ${relBar}
    </div>${renderSummaryDomainPanels(r)}${evTable}
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3 flex flex-wrap items-center justify-between gap-2 text-xs font-mono">
      <button type="button" data-open-dossier="${prevId}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] cursor-pointer">&larr; ${esc(prevLbl)}</button>
      <button type="button" data-back-to-top="1" class="px-3 py-1 rounded bg-[var(--background)] border border-[var(--primary)] text-[var(--primary)] font-semibold cursor-pointer">&uarr; Back to Top of Page</button>
      <button type="button" data-open-dossier="${nextId}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] cursor-pointer">${esc(nextLbl)} &rarr;</button>
    </div>`;
    initDossierScrollspy();
    return;
  }

  const cisForAtlas = DATA_CIS.filter(c => c.pid===r.id || c.sc===r.id);
  const atlasBtns = cisForAtlas.map(c => {
    const url = `https://deepmind.google.com/science/alphagenome/atlas?q=${c.chr}:${Math.max(1,Number(c.lo)-250)}-${Number(c.hi)+250}&m=locus&lItems=avi,section:RNA_SEQ,section:SPLICE_JUNCTIONS,section:DNASE`;
    return `<a href="${url}" target="_blank" rel="noopener noreferrer" class="px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs">${c.lead?'★ ':''}${esc(c.gene)} &middot; Window #${c.rk} Atlas &nearr;</a>`;
  }).join('') + (isFullExplorer && cisForAtlas.length ? `<button type="button" data-jump-intervals="${esc(r.id)}" class="px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs cursor-pointer">Inspect Splice Windows &rarr;</button>` : (cisForAtlas.length && location.protocol !== 'about:' ? `<a href="../CARBON_ALS_INTERACTIVE_EXPLORER.html#intervals/${esc(r.id)}" class="px-2 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs">Inspect Splice Windows in Explorer &rarr;</a>` : ''));
  const hurdleHtml = r.hurdles && r.hurdles !== 'NONE'
    ? r.hurdles.split(';').map(h=>`<div class="leading-relaxed">&bull; ${esc(formatHurdle(h))}</div>`).join('')
    : '<div class="text-[var(--muted-foreground)]">None</div>';
  const mCol = r.dec === 'KEEP_CORE' ? 'border-l-[var(--success)]' : 'border-l-[var(--warning)]';
  const mTxt = r.dec === 'KEEP_CORE' ? 'text-[var(--success)]' : 'text-[var(--warning)]';
  const mHdr = r.dec === 'KEEP_CORE'
    ? 'ADJUDICATION RATIONALE: KEEP &middot; CORE'
    : 'ADJUDICATION RATIONALE: KEEP &middot; EXPLORATORY (UNTESTED &ne; FALSIFIED)';
  const mGPills = genePortalPills(r.id);

  const vb = w.verdict_box || {};
  const hasShortGates = Array.isArray(vb.pass_short) && vb.pass_short.length && Array.isArray(vb.kill_short) && vb.kill_short.length;
  const renderShortGateBullets = (items, isKill) => `<ul class="prose-body list-disc pl-4 space-y-1.5 text-xs text-[var(--foreground)] leading-relaxed">${items.map(([hd, bd]) => `<li class="break-words"><strong class="font-semibold ${isKill ? 'text-[var(--error)]' : 'text-[var(--foreground)]'}">${esc(hd)}:</strong> ${escLink(bd, r.id)}</li>`).join('')}</ul>`;
  const execSummaryHtml = vb.exec_bluf
    ? `<div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] border-l-4 ${mCol} space-y-2.5">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="font-mono font-bold text-xs ${mTxt}">${mHdr}</div>
          <span class="font-mono text-xs text-[var(--muted-foreground)]">Executive Summary</span>
        </div>
        <p class="prose-body text-xs font-medium text-[var(--foreground)] leading-relaxed">${escLink(vb.exec_bluf, r.id)}</p>
        <details class="audit-drawer rounded bg-[var(--card)] border border-[var(--card-border)] p-2.5">
          <summary class="audit-sum text-xs select-none"><span class="audit-tri" aria-hidden="true"></span><span class="font-mono font-semibold text-[var(--muted-foreground)]">Extended Biological Premise &amp; Full Adjudication Rationale</span></summary>
          <div class="pt-2.5 mt-2 border-t border-[var(--card-border)] space-y-3">
            <div class="prose-body space-y-1"><div class="font-mono font-semibold text-xs text-[var(--primary)]">Biological Hypothesis</div>${formatProseParas(s && s.hyp ? s.hyp : w.subtitle, r.id, 'space-y-1.5', 'text-[var(--muted-foreground)]')}</div>
            <div class="prose-body space-y-1"><div class="font-mono font-semibold text-xs ${mTxt}">Detailed Adjudication Rationale</div>${formatProseParas(s ? s.verdict : '', r.id, 'space-y-1.5', 'text-[var(--muted-foreground)]')}</div>
          </div>
        </details>
      </div>`
    : `${renderEdgeRibbon(s, r.id)}
      <div class="cq-2-wide gap-2.5 text-xs">
        <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] border-l-4 border-l-[var(--primary)] space-y-2">
          <div class="font-mono font-bold text-[var(--primary)]">CANDIDATE &amp; BIOLOGICAL HYPOTHESIS</div>
          <div class="prose-body">${formatProseParas(s && s.hyp ? s.hyp : w.subtitle, r.id, 'space-y-2')}</div>
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] border-l-4 ${mCol} space-y-2">
          <div class="font-mono font-bold ${mTxt}">${mHdr}</div>
          <div class="prose-body">${formatProseParas(s ? s.verdict : '', r.id, 'space-y-2')}</div>
        </div>
      </div>`;
  const gatesSectionHtml = hasShortGates
    ? `<div class="space-y-2.5">
        <div class="cq-2-wide gap-2.5">
          <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] border-l-4 border-l-[var(--success)] space-y-2">
            <div class="font-mono font-bold text-xs text-[var(--success)]">&#10003; GO CRITERIA (ADVANCE THRESHOLDS)</div>
            ${renderShortGateBullets(vb.pass_short, false)}
          </div>
          <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] border-l-4 border-l-[var(--error)] space-y-2">
            <div class="font-mono font-bold text-xs text-[var(--error)]">&#10005; NO-GO CRITERIA (STOPPING THRESHOLDS)</div>
            ${renderShortGateBullets(vb.kill_short, true)}
          </div>
        </div>
        <details class="audit-drawer rounded-lg bg-[var(--background)] border border-[var(--card-border)] p-3">
          <summary class="audit-sum text-xs select-none"><span class="audit-tri" aria-hidden="true"></span><span class="font-mono font-semibold text-[var(--foreground)]">Full Protocol Parameters, Assay Specifications &amp; Sizing Details</span></summary>
          <div class="pt-2.5 mt-2.5 border-t border-[var(--card-border)] space-y-3">
            <div class="prose-body space-y-1.5"><div class="font-mono font-semibold text-xs text-[var(--success)]">Detailed Go Criteria</div>${formatGateList(vb.pass_gate, r.id, false)}</div>
            <div class="prose-body space-y-1.5"><div class="font-mono font-semibold text-xs text-[var(--error)]">Detailed No-Go Stopping Criteria</div>${formatGateList(vb.kill_gate, r.id, true)}</div>
          </div>
        </details>
      </div>`
    : `<div class="cq-2-wide gap-2.5">
        <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] border-l-4 border-l-[var(--success)] space-y-2 text-xs">
          <div class="font-mono font-bold text-[var(--success)]">&#10003; GO CRITERIA (ADVANCE THRESHOLDS)</div>
          <div class="prose-body">${formatGateList(vb.pass_gate, r.id, false)}</div>
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--card-border)] border-l-4 border-l-[var(--error)] space-y-2 text-xs">
          <div class="font-mono font-bold text-[var(--error)]">&#10005; NO-GO CRITERIA (STOPPING THRESHOLDS)</div>
          <div class="prose-body">${formatGateList(vb.kill_gate, r.id, true)}</div>
        </div>
      </div>`;
  const sm = w.safety_meta || null;
  const safetyStatusHtml = sm ? r5StatusBadge(sm.status, sm.tone) : `<span class="font-mono text-xs text-[var(--muted-foreground)]">${w.safety.length} risk dimensions</span>`;
  const safetyBlufHtml = (sm && sm.bluf)
    ? `<div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] border-l-4 ${r5ToneBorder(sm.tone)}">
        <p class="prose-body text-xs font-medium text-[var(--foreground)] leading-relaxed">${escLink(sm.bluf, r.id)}</p>
      </div>`
    : '';
  const structTableHtml = (sm && sm.struct_table) ? renderR5MiniTable(sm.struct_table, r.id) : '';
  const structVisibleText = (sm && sm.struct_bluf) ? sm.struct_bluf : w.struct_note;
  const safetyAuditItems = [];
  if(sm && sm.struct_bluf && w.struct_note) safetyAuditItems.push(['Full 3D Structural & Crystallographic Breakdown', w.struct_note]);
  if(sm && Array.isArray(sm.audit_notes)) sm.audit_notes.forEach(item => safetyAuditItems.push(item));
  const safetyAuditHtml = safetyAuditItems.length
    ? `<details class="r5-audit audit-drawer rounded-lg bg-[var(--background)] border border-[var(--card-border)] p-3">
        <summary class="r5-sum text-xs select-none"><span class="r5-tri" aria-hidden="true"></span><span class="font-mono font-semibold text-[var(--foreground)]">Structural &amp; Safety Technical Breakdown</span><span class="font-mono text-[var(--muted-foreground)]">(${safetyAuditItems.length} ${safetyAuditItems.length === 1 ? 'note' : 'notes'})</span></summary>
        <div class="pt-2.5 mt-2.5 border-t border-[var(--card-border)]"><div class="prose-body space-y-2.5">${safetyAuditItems.map(([lbl, txt]) => `<div class="space-y-1"><div class="font-semibold text-xs text-[var(--foreground)]">${esc(lbl)}</div>${formatProseParas(txt, r.id, 'space-y-1.5', 'text-[var(--muted-foreground)]')}</div>`).join('')}</div></div>
      </details>`
    : '';

  box.innerHTML = `
    ${secJumpBar}
    <div id="sec-overview" tabindex="-1" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-3">
      <div class="flex flex-wrap items-start justify-between gap-2 border-b border-[var(--card-border)] pb-2.5">
        <div class="min-w-0">
          <div class="flex flex-wrap items-center gap-2">
            <span class="px-2 py-0.5 rounded bg-[var(--primary)] text-[var(--primary-foreground)] font-mono font-bold text-xs" title="${isDossierTopTier(r.tier) ? `Translational Priority Rank #${r.rk}/${DATA_PORT.length} · Evidence #${r.brk}/${DATA_PORT.length}` : `${esc(dossierTierBand(r.tier))} evidence band (deterministic row #${r.rk}/${DATA_PORT.length}; sorted evidence-first by tier, Keep·Core, primary evidence basis, validation steps, and accession ID; not a cardinal probability score) · Evidence #${r.brk}/${DATA_PORT.length}`}">${isDossierTopTier(r.tier) ? `Priority #${r.rk}/${DATA_PORT.length} (Evidence #${r.brk})` : `${esc(dossierTierBand(r.tier))} &middot; Band (Evid #${r.brk})`} &middot; ${esc(r.id)}</span>
            ${decBadge(r.dec, r.id, r.epi)}
            <span class="px-2 py-0.5 rounded border border-[var(--border)] font-medium text-xs">${esc(humanizeEnum(r.tier))}</span>
            ${whitespaceBadge(r.ws)}
            ${(r.crowd && !r.crowd.startsWith('N/A')) ? `<span class="px-2 py-0.5 rounded border border-[var(--border)] font-mono text-xs text-[var(--muted-foreground)]">${escLink(r.crowd, r.id)}</span>` : ''}
          </div>
          <${isFullExplorer?'h2':'h1'} class="text-base font-bold mt-1 break-words">${esc(r.name)}: <span class="font-normal text-[var(--muted-foreground)]">${esc(w.subtitle)}</span></${isFullExplorer?'h2':'h1'}>
          <div class="text-xs font-mono text-[var(--muted-foreground)] mt-0.5">${esc(humanizeEnum(r.trl))} &middot; ${esc(humanizeEnum(r.gate))} &middot; ${esc(humanizeEnum(r.basis))}${mGPills ? ' &middot; ' + mGPills : ''}</div>
        </div>
        <div class="flex items-center gap-1.5 flex-wrap min-w-0">
          ${fromPortBtn}
          ${trialsPill}
          ${updPill}
          ${isFullExplorer ? `<button type="button" data-jump-rep-cand="${esc(r.id)}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs cursor-pointer">Verify in Replication &rarr;</button>` : ''}
          ${(typeof window !== 'undefined' && window.PUBLIC_WEB_EXPORT && isFullExplorer) ? `<a href="./monographs/${esc(r.id)}.html" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] text-[var(--link)] font-mono text-xs" title="Open printable and citable standalone report">Print / Cite Report &nearr;</a>` : ''}
          <button type="button" data-open-dossier="${prevId}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs cursor-pointer" title="${isFullExplorer ? 'Previous candidate ([ key)' : 'Previous monograph ([ key)'}">&larr; ${esc(prevLbl)}</button>
          <button type="button" data-open-dossier="${nextId}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-xs cursor-pointer" title="${isFullExplorer ? 'Next candidate (] key)' : 'Next monograph (] key)'}">${esc(nextLbl)} &rarr;</button>
        </div>
      </div>
      ${execSummaryHtml}
      ${gatesSectionHtml}
      <div class="cq-6 gap-2">
        ${w.ident.map(([k,v])=>`<div class="p-2 rounded bg-[var(--background)] border border-[var(--card-border)] leading-normal"><div class="text-[var(--muted-foreground)] font-mono text-xs">${esc(k)}</div><div class="kpi-val font-semibold mt-0.5 break-words">${escLink(v, r.id)}</div></div>`).join('')}
      </div>
      <div class="flex flex-wrap items-center gap-1.5 text-xs pt-0.5"><span class="text-[var(--muted-foreground)]">Related:</span>${w.related.map(x=>{const rp=DATA_PORT.find(q=>q.id===x); const rShort=x==='EALS-005'?'Excitability PD':(rp?(rp.sym || rp.name.split(/[\\s(/]/)[0]):''); const rPfx=rp?(_chipTag(rp)+' '):''; const rTip=rp?`${_chipTag(rp)} ${rp.name} (${rp.id})`:x; return `<button type="button" data-open-dossier="${esc(x)}" title="${esc(rTip)}" class="px-2 py-0.5 rounded border border-[var(--border)] hover:border-[var(--primary)] font-mono text-[var(--link)] cursor-pointer">${esc(rPfx)}${esc(rShort || x)} &middot; ${esc(x)} &rarr;</button>`;}).join('')}</div>
    </div>

    <div id="sec-cascade" tabindex="-1" class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-2.5">
      <div class="flex items-center justify-between gap-2 flex-wrap"><${secH} class="text-sm font-semibold">Pathogenic Mechanism &amp; Modality Rationale</${secH}><span class="font-mono text-xs text-[var(--muted-foreground)]">Steps 1&ndash;3: Pathogenic Cascade &rarr; Step 4: Intervention</span></div>
      ${renderCausalGrid(w.causal, r.id)}
    </div>

    <div id="sec-evidence-viz" tabindex="-1" class="grid grid-cols-1 xl:grid-cols-12 gap-3">
      <div class="xl:col-span-6 bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-2.5">
        <div class="flex items-center justify-between gap-2 flex-wrap"><${secH} class="text-sm font-semibold">Multi-Cohort Quantitative Evidence</${secH}><span class="font-mono text-xs text-[var(--muted-foreground)]">Scale-Separated Tracks &middot; Empirical Data vs. Modeled Estimates</span></div>
        ${renderEvidenceMatrix(w.ev_matrix, r.id)}
      </div>
      <div class="xl:col-span-6 bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-2">
        <${secH} class="text-sm font-semibold">${esc(w.sig_fig.title)}</${secH}>
        <div class="overflow-x-auto pb-1"><div class="min-w-[520px] sm:min-w-0 w-full max-w-[560px] mx-auto">${renderSignatureSvg(r.id, w.sig_fig)}</div></div>
        <p class="prose-body text-[var(--muted-foreground)] text-xs leading-relaxed">${escLink(w.sig_fig.caption, r.id)}</p>
        ${w.sig_fig.caption_detail ? `<details class="audit-drawer rounded bg-[var(--background)] border border-[var(--card-border)] p-2.5 mt-1"><summary class="audit-sum text-xs select-none"><span class="audit-tri" aria-hidden="true"></span><span class="font-mono font-semibold text-[var(--foreground)]">Model Calibration, Parameter Regimes &amp; Reference Constants</span></summary><div class="prose-body text-xs text-[var(--muted-foreground)] leading-relaxed pt-2 mt-2 border-t border-[var(--card-border)]">${escLink(w.sig_fig.caption_detail, r.id)}</div></details>` : ''}
        ${atlasBtns?`<div class="flex flex-wrap gap-1.5 pt-1">${atlasBtns}</div>`:''}
      </div>
    </div>

    <div id="sec-5rs" role="region" aria-label="5R Translational Assessment" tabindex="-1" class="space-y-3">
      <div class="bg-[var(--card)] border border-[var(--border)] rounded-lg px-4 py-2.5 flex flex-wrap items-center justify-between gap-2">
        <span class="text-xs font-mono font-semibold text-[var(--foreground)]">5R Translational Assessment</span>
        <button type="button" data-toggle-5r-all="1" aria-expanded="false" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] bg-[var(--background)] font-mono text-xs text-[var(--link)] cursor-pointer">Expand all technical notes</button>
      </div>
      ${w.sections[0] ? renderR5Card(w.sections[0], 0, r.id, secH) : ''}
      ${w.sections[1] ? renderR5Card(w.sections[1], 1, r.id, secH) : ''}
      <section id="sec-safety" aria-labelledby="sec-safety-h" tabindex="-1" class="r5-card bg-[var(--card)] border border-[var(--border)] rounded-lg p-4 space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--card-border)] pb-2">
          <div class="flex flex-wrap items-center gap-2 min-w-0">
            <span class="px-1.5 py-0.5 rounded bg-[var(--background)] border border-[var(--border)] font-mono font-bold text-xs text-[var(--primary)] shrink-0">03</span>
            <${secH} id="sec-safety-h" class="text-sm font-semibold text-[var(--foreground)]"><span class="font-mono text-xs text-[var(--primary)]">Right Safety:</span> Target Safety Assessment (TSA) &amp; 3D Structural Profile</${secH}>
          </div>
          ${safetyStatusHtml}
        </div>
        ${safetyBlufHtml}
        <div class="space-y-2">
          ${w.safety.map(([lbl,st,note])=>`<div class="p-3 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
            <div class="flex flex-wrap items-center justify-between gap-2 text-xs"><span class="font-semibold text-[var(--foreground)]">${esc(lbl)}</span>${riskStateBadge(st)}</div>
            <div class="prose-body text-xs text-[var(--muted-foreground)] leading-relaxed">${escLink(note, r.id)}</div>
          </div>`).join('')}
        </div>
        <div class="p-3.5 rounded-lg bg-[var(--background)] border border-[var(--border)] space-y-2.5">
          <div class="font-mono font-bold text-xs text-[var(--primary)]">3D Structure &amp; Biophysical Profile</div>
          <div class="prose-body">${formatProseParas(structVisibleText, r.id, 'space-y-1.5', 'text-[var(--foreground)]')}</div>
          ${structTableHtml}
        </div>
        ${safetyAuditHtml}
      </section>
      ${w.sections.slice(2).map((sObj, sIdx) => renderR5Card(sObj, sIdx + 2, r.id, secH)).join('')}
    </div>
    ${renderSummaryDomainPanels(r)}${evTable}
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-lg p-3 flex flex-wrap items-center justify-between gap-2 text-xs font-mono">
      <button type="button" data-open-dossier="${prevId}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] cursor-pointer">&larr; ${esc(prevLbl)}</button>
      <button type="button" data-back-to-top="1" class="px-3 py-1 rounded bg-[var(--background)] border border-[var(--primary)] text-[var(--primary)] font-semibold cursor-pointer">&uarr; Back to Top of Page</button>
      <button type="button" data-open-dossier="${nextId}" class="px-2.5 py-1 rounded border border-[var(--border)] hover:border-[var(--primary)] cursor-pointer">${esc(nextLbl)} &rarr;</button>
    </div>`;
  bindR5ControlsOnce();
  syncR5ToggleButton();
  initDossierScrollspy();
}

function initDossierScrollspy(){
  if(typeof document === 'undefined' || typeof window === 'undefined') return;
  if(window._mwgSecObs){ try { window._mwgSecObs.disconnect(); } catch(_e) {} window._mwgSecObs = null; }
  const toc = document.querySelector('#d-content .sec-toc');
  if(!toc) return;
  const links = Array.from(toc.querySelectorAll('a[href^="#sec-"]'));
  if(!links.length) return;
  const supportsStg = Boolean(window.CSS && CSS.supports && CSS.supports('scroll-target-group: auto'));
  if(supportsStg){
    const syncAria = () => {
      const cur = toc.querySelector('a:target-current') || links[0];
      links.forEach(a => a.setAttribute('aria-current', a === cur ? 'true' : 'false'));
    };
    syncAria();
    if(!window._mwgStgBound){
      window._mwgStgBound = true;
      document.addEventListener('scrollend', () => {
        const t = document.querySelector('#d-content .sec-toc');
        if(!t) return;
        const ls = Array.from(t.querySelectorAll('a[href^="#sec-"]'));
        const c = t.querySelector('a:target-current') || ls[0];
        ls.forEach(a => a.setAttribute('aria-current', a === c ? 'true' : 'false'));
      });
    }
    return;
  }
  if(typeof IntersectionObserver === 'undefined') return;
  const secs = links.map(a => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
  const setAct = id => {
    links.forEach(a => {
      const on = a.getAttribute('href') === '#' + id;
      a.classList.toggle('target-current', on);
      a.setAttribute('aria-current', on ? 'true' : 'false');
    });
  };
  if(secs.length) setAct(secs[0].id);
  const obs = new IntersectionObserver(entries => {
    for(const ent of entries){
      if(ent.isIntersecting){ setAct(ent.target.id); break; }
    }
  }, { rootMargin: '-20% 0px -65% 0px', threshold: 0 });
  secs.forEach(s => obs.observe(s));
  window._mwgSecObs = obs;
}
"""
