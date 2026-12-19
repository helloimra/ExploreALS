"""Client-side Dossier Standard v3 core: deterministic CURIE linkifier, 3-tier Causal Grid, Cleveland Lollipop/CI Matrix, & GRCh38 Locus SVG."""
from __future__ import annotations

from collections.abc import Iterable
import json
import re

_PDB_EXPLICIT_RE = re.compile(
    r"\bPDBs?(?:[:\s]+|\s*\()([0-9][A-Za-z0-9]{3}(?:(?:/|,\s*)[0-9][A-Za-z0-9]{3})*)"
)
_PDB_TOKEN_RE = re.compile(r"[0-9][A-Za-z0-9]{3}")
_PDB_ID_VALID_RE = re.compile(r"^[0-9](?=.*[A-Za-z])[A-Za-z0-9]{3}$")

BASELINE_BARE_PDB_IDS: tuple[str, ...] = (
    "7DJT", "9TZY", "9TZW", "7ANW", "7NAL", "7CM5", "7CM6", "9UGA", "33GI", "34BH", "9UGJ",
    "10RA", "10RB", "10RC", "9MW1", "9MW2", "22SA", "22SB", "7CR2", "7CR0", "4KC3", "2Z0D",
    "3NMR", "2DNH", "6VN8", "1XFD", "7K2V", "3KYQ", "6J74", "3EGD", "3V5Z", "6VCD", "6C1R",
    "1MQS", "1Y9J", "1PK6", "5O33", "2OOQ", "5YPO", "6TNQ", "1DUX", "4XYJ", "6MJW", "6LRC",
    "6NT5", "4KSY", "6MXE", "6OFB", "3P8C", "8R0J", "8R02", "8RKS", "9Q8M", "5UZ0", "5UY8",
    "1P4R", "1PL0", "1PKX", "8TM7", "9WDD", "8Y55", "7MO0", "7K0M", "9T17", "9S2E", "5NRO",
    "6ZYJ", "7ALV", "8EJ4", "9XGR", "9XHG", "5HK1", "6DJZ", "9QYM", "8F7L", "8IVU", "9IWT",
    "8AXR", "9MDC", "9C8T", "6MR5", "10AI", "5EDU", "5SYM", "5SYN", "22UK", "9VSQ", "9VSR",
    "8DHM", "8VIC", "7UNL", "7UNM", "8FY5", "9VSP", "5EOA", "6NT9", "6RSU", "9FOF", "9FOR",
    "9JO3", "9KZC", "9UXC", "8VJB", "6V22", "8QUD",
    "7S0Q", "6LTJ", "7VDV", "6V35", "9JO4", "10AD", "8GHF", "8S3E",
    "23QZ", "32SR", "47NH",
)


def extract_pdb_ids_from_objects(*objs: object) -> tuple[str, ...]:
    """Extract sorted unique 4-char RCSB PDB IDs cited as 'PDB XXXX' or slash/comma chains across objects."""
    found: set[str] = set()
    for obj in objs:
        blob = obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False, default=str)
        for m in _PDB_EXPLICIT_RE.finditer(blob):
            for tok in _PDB_TOKEN_RE.findall(m.group(1)):
                pid = tok.upper()
                if _PDB_ID_VALID_RE.match(pid):
                    found.add(pid)
    return tuple(sorted(found))


_DOSSIER_JS_SVG_CORE_TEMPLATE = """
const GENE_ENSG = {
  'EALS-030':'ENSG00000004139', 'EALS-006':'ENSG00000075043', 'EALS-031':'ENSG00000134460', 'EALS-001':'ENSG00000130477',
  'EALS-002':'ENSG00000104435', 'EALS-007':'ENSG00000115602', 'EALS-034':'ENSG00000168397', 'EALS-035':'ENSG00000160145',
  'EALS-036':'ENSG00000196090', 'EALS-037':'ENSG00000161082', 'EALS-038':'ENSG00000106772', 'EALS-039':'ENSG00000067057',
  'EALS-040':'ENSG00000171853', 'EALS-041':'ENSG00000126767', 'EALS-042':'ENSG00000170579', 'EALS-043':'ENSG00000130226',
  'EALS-044':'ENSG00000175497', 'EALS-045':'ENSG00000172757', 'EALS-046':'ENSG00000069535', 'EALS-047':'ENSG00000197405',
  'EALS-016':'ENSG00000118564', 'EALS-019':'ENSG00000162434', 'EALS-020':'ENSG00000115020',
  'EALS-022':'ENSG00000135924', 'EALS-023':'ENSG00000106636', 'EALS-024':'ENSG00000125730', 'EALS-053':'ENSG00000164430',
  'EALS-054':'ENSG00000172890', 'EALS-055':'ENSG00000055163', 'EALS-056':'ENSG00000168259', 'EALS-057':'ENSG00000160226', 'EALS-058':'ENSG00000183735', 'EALS-059':'ENSG00000156113', 'EALS-060':'ENSG00000077080', 'EALS-061':'ENSG00000171105', 'EALS-062':'ENSG00000127419',
  ABCC5:'ENSG00000114770', ACKR1:'ENSG00000213088', ACTL6A:'ENSG00000136518', ACTL6B:'ENSG00000077080', AGAP2:'ENSG00000135439', AK4:'ENSG00000162433', AKR1B1:'ENSG00000085662', AP1G2:'ENSG00000213983', ARHGEF11:'ENSG00000132694', ATG4B:'ENSG00000168397', ATIC:'ENSG00000138363', ATP6V1A:'ENSG00000114573', ATXN2:'ENSG00000204842',
  BMPR1A:'ENSG00000107779', BORCS6:'ENSG00000196544', BORCS7:'ENSG00000166275', BRSK2:'ENSG00000174672', C1QA:'ENSG00000173372', C1QB:'ENSG00000173369', C1QC:'ENSG00000159189',
  C3:'ENSG00000125730', C4B:'ENSG00000224389', C5AR1:'ENSG00000197405', CA4:'ENSG00000167434', CACNG2:'ENSG00000166862', CAPG:'ENSG00000042493', CAPN2:'ENSG00000162909', CCL2:'ENSG00000108691',
  CELF5:'ENSG00000161082', CFL1:'ENSG00000172757', CGAS:'ENSG00000164430', CHI3L1:'ENSG00000133048', CHI3L2:'ENSG00000064886',
  CHIT1:'ENSG00000133063', CHMP2B:'ENSG00000083937', CHMP7:'ENSG00000147457', CLDN5:'ENSG00000184113', CLK3:'ENSG00000179335',
  CLOCK:'ENSG00000134852', CTNNB1:'ENSG00000168036', CXCL10:'ENSG00000169245', CYFIP1:'ENSG00000273749', CYFIP2:'ENSG00000055163', DAB1:'ENSG00000173406', DDB1:'ENSG00000167986', DDX1:'ENSG00000079785',
  DENR:'ENSG00000139726', DLGAP1:'ENSG00000170579', DNAJB2:'ENSG00000135924', DNAJC7:'ENSG00000168259', DPP10:'ENSG00000175497',
  DPP6:'ENSG00000130226', ELK1:'ENSG00000126767', ELOC:'ENSG00000154582', EPHA4:'ENSG00000116106', ERBB4:'ENSG00000178568',
  ETV3:'ENSG00000117036', FBXL5:'ENSG00000118564', FUS:'ENSG00000089280', G2E3:'ENSG00000092140', GDI2:'ENSG00000057608',
  GOSR1:'ENSG00000108587', GPNMB:'ENSG00000136235', GPR156:'ENSG00000175697', GPX3:'ENSG00000211445', GRN:'ENSG00000030582', GTF3C1:'ENSG00000077235', GZMB:'ENSG00000100453', HDAC6:'ENSG00000094631', HIPK2:'ENSG00000064393', IFI16:'ENSG00000163565', IFIT1:'ENSG00000185745', IFNAR1:'ENSG00000142166', IGF1R:'ENSG00000140443', IGF2:'ENSG00000167244', IL1RL1:'ENSG00000115602',
  IL2RA:'ENSG00000134460', IKBKE:'ENSG00000263528', INSR:'ENSG00000171105', INSRR:'ENSG00000027644', IQGAP1:'ENSG00000140575', IREB2:'ENSG00000136381', IRF1:'ENSG00000125347', JAK1:'ENSG00000162434',
  JAK2:'ENSG00000096968', KALRN:'ENSG00000160145', KCND3:'ENSG00000171385', KCNMA1:'ENSG00000156113', KCNMB1:'ENSG00000145936', KCNMB4:'ENSG00000135643', KCNQ2:'ENSG00000075043',
  KCNQ3:'ENSG00000184156', KIF1A:'ENSG00000130294', KIF5A:'ENSG00000155980', KIFC2:'ENSG00000167702', MAOB:'ENSG00000069535', MAP2K7:'ENSG00000076984', MEGF10:'ENSG00000145794', METTL21A:'ENSG00000144401', MFSD2A:'ENSG00000168389', MIB2:'ENSG00000197530',
  MYO18A:'ENSG00000196535', MYOCD:'ENSG00000141052', NADSYN1:'ENSG00000172890', NAE1:'ENSG00000159593', NAMPT:'ENSG00000105835', NAPRT:'ENSG00000147813', NEFH:'ENSG00000100285', NEFL:'ENSG00000277586', NEK1:'ENSG00000137601', NMNAT1:'ENSG00000173614', NMNAT2:'ENSG00000157064', NSF:'ENSG00000073969', NUP50:'ENSG00000093000', OGT:'ENSG00000147162', OPTN:'ENSG00000123240', PAFAH1B1:'ENSG00000007168', PARP1:'ENSG00000143799',
  PFKP:'ENSG00000067057', PIKFYVE:'ENSG00000115020', PPA2:'ENSG00000138777', PRUNE2:'ENSG00000106772', PSMB8:'ENSG00000204264',
  PTAR1:'ENSG00000188647', PTCH1:'ENSG00000185920', PTPRT:'ENSG00000196090', RIPK1:'ENSG00000137275', RRM2:'ENSG00000171848', RSAD2:'ENSG00000134321', SARM1:'ENSG00000004139', SCFD1:'ENSG00000092108',
  SEC22B:'ENSG00000265808', SLC12A5:'ENSG00000124140', SLCO1A2:'ENSG00000084453', SMARCA2:'ENSG00000080503', SMARCC2:'ENSG00000139613', SMARCD3:'ENSG00000082014', SNPH:'ENSG00000101298', SOD1:'ENSG00000142168', SORCS2:'ENSG00000184985', SPTLC1:'ENSG00000090054', SPTLC2:'ENSG00000100596', SRPK2:'ENSG00000135250', STAT1:'ENSG00000115415', STAT2:'ENSG00000170581',
  STING1:'ENSG00000184584', STMN2:'ENSG00000104435', STX5:'ENSG00000162236', SYF2:'ENSG00000117614', SYT7:'ENSG00000011347', TARDBP:'ENSG00000120948', TBK1:'ENSG00000183735', TENM2:'ENSG00000145934', TFRC:'ENSG00000072274', TMEM106B:'ENSG00000106460', TNIP1:'ENSG00000145901', TRAPPC12:'ENSG00000171853',
  TYK2:'ENSG00000105397', UBA3:'ENSG00000144744', UNC13A:'ENSG00000130477', VAPB:'ENSG00000124164', VCP:'ENSG00000165280', VPS35:'ENSG00000069329', XPO4:'ENSG00000132953', YKT6:'ENSG00000106636', ZFAT:'ENSG00000066827', ZNF783:'ENSG00000204946',
  ARPP21:'ENSG00000172995', BAG3:'ENSG00000151929', BAG6:'ENSG00000204463', BTK:'ENSG00000010671', C21ORF2:'ENSG00000160226', CASP1:'ENSG00000137752', CFAP410:'ENSG00000160226', CLCN7:'ENSG00000103249', CPLX1:'ENSG00000168993', DGKQ:'ENSG00000145214', DNAJB6:'ENSG00000105993', EHMT2:'ENSG00000204371', GAK:'ENSG00000178950', GRM5:'ENSG00000168959', HSPB8:'ENSG00000152137', IDUA:'ENSG00000127415', KPNB1:'ENSG00000108424', NCKAP1:'ENSG00000061676', NEK7:'ENSG00000151414', NFE2L2:'ENSG00000116044', NLRC4:'ENSG00000091106', NLRP3:'ENSG00000162711', NPTX2:'ENSG00000106236', P2RX7:'ENSG00000089041', RILP:'ENSG00000167705', SFPQ:'ENSG00000116560', SIGMAR1:'ENSG00000147955', SLITRK2:'ENSG00000185985', SPATA2:'ENSG00000158480', TIA1:'ENSG00000116001', TLR4:'ENSG00000136869', TMEM175:'ENSG00000127419'
};
const CHEMBL_COMPOUNDS = new Set([
  'CHEMBL1200798','CHEMBL1201438','CHEMBL1214124','CHEMBL124363','CHEMBL1456','CHEMBL161',
  'CHEMBL2105759','CHEMBL2365743','CHEMBL289228','CHEMBL298734','CHEMBL35','CHEMBL3545058',
  'CHEMBL3752910','CHEMBL3989871','CHEMBL41355','CHEMBL4297372','CHEMBL4297643','CHEMBL4297672','CHEMBL4448176','CHEMBL5189857','CHEMBL5653589','CHEMBL589',
  'CHEMBL621','CHEMBL744','CHEMBL778','CHEMBL807','CHEMBL83','CHEMBL866'
]);
const ACC_TOKEN_RE = /(?<![A-Za-z0-9])(?:PMID:(\\d{5,9})|(PMC\\d{6,9})|(?:DOI:\\s*)?(10\\.\\d{4,9}\\/[^\\s,;\\]\\u00b7&<>"]+)|(NCT\\d{8})|(AAN2026-\\d{6})|(ACTRN\\d{14})|ISRCTN(\\d{8})|(CTR\\d{8})|(EUCT(?:R)?(?:[:\\-\\s]+)?\\d{4}-\\d{6}-\\d{2}(?:-\\d{2})?|EudraCT[:\\s]+\\d{4}-\\d{6}-\\d{2})|(jRCTs?\\d{9,10})|(ChiCTR\\d{10}|UMIN\\d{9}|DRKS\\d{8})|((?:WO20\\d{8}|US\\d{7,11}|CA\\d{7})(?:[A-Z]\\d?)?)|PDB[:\\s]+([0-9][A-Za-z0-9]{3})|(__BARE_PDB_ALT__)|(CHEMBL\\d+)|CID:(\\d+)|(ENS[GT]\\d{11})(?:\\.\\d+)?|HGNC:(\\d+)|MGI:(\\d+)|OMIM[:\\s]+(\\d{6})|AF-([A-Z0-9]{6,10})(?:-F\\d+)?|((?:O14490|O14522|O15498|O43526|O43822|O60229|O60674|O75396|O94805|O95249|O96019|P02745|P02746|P02747|P02768|P02769|P06213|P19419|P23458|P23528|P25686|P27338|P28062|P42658|P42779|P43490|P46459|P50395|P60568|Q01638|Q01813|Q12791|Q13190|Q16666|Q6IA69|Q6SZW1|Q7L622|Q86WV6|Q8C6L5|Q8N608|Q8N6W0|Q8N884|Q8WUY3|Q8WVM8|Q8WVT3|Q93045|Q96F07|Q99615|Q9BSA9|Q9UHD2|Q9UKA1|Q9UPW8|Q9Y4P1)(?:-\\d+)?)|(gnomAD\\s+(?:v4(?:\\.\\d+)*|r4|v2\\.1\\.1))|(GCST\\d{6,9})|(GSE\\d{4,8}|GSM\\d{6,8})|(PXD\\d{5,8})|(PRJNA\\d{5,9})|(syn\\d{6,10})|(rs\\d{3,12})|(mmc[245]\\.xlsx))(?![A-Za-z0-9])/g;

function mkExtA(url, lbl){
  return `<a href="${url}" target="_blank" rel="noopener noreferrer" class="text-[var(--link)] underline decoration-dotted underline-offset-2 hover:decoration-solid">${lbl}</a>`;
}
function linkifyAcc(escapedStr, geneCtx){
  if(!escapedStr) return '';
  return String(escapedStr).replace(ACC_TOKEN_RE, (full, pmid, pmc, doi, nct, aan, actrn, isrctn, ctr, euct, jrct, ictrp, pat, pdbPref, pdbBare, chembl, cid, ens, hgnc, mgi, omim, af, uniprot, gnomad, gcst, gse, pxd, prjna, syn, rsid, mmc, offset, wholeStr) => {
    if(pmid) return mkExtA('https://pubmed.ncbi.nlm.nih.gov/' + pmid + '/', full);
    if(pmc) return mkExtA('https://pmc.ncbi.nlm.nih.gov/articles/' + pmc + '/', full);
    if(doi){
      let clean = doi, trail = '';
      while(clean.length > 4){
        const ch = clean[clean.length - 1];
        const openN = (clean.match(/\\(/g)||[]).length, closeN = (clean.match(/\\)/g)||[]).length;
        if(ch === '.' || ch === ':' || (ch === ')' && closeN > openN)){
          trail = ch + trail;
          clean = clean.slice(0, -1);
        } else break;
      }
      const vis = full.slice(0, full.length - trail.length);
      return mkExtA('https://doi.org/' + clean, vis) + trail;
    }
    if(nct) return mkExtA('https://clinicaltrials.gov/study/' + nct, full);
    if(aan) return mkExtA('https://index.mirasmart.com/AAN2026/PDFfiles/' + aan + '.html', full);
    if(actrn) return mkExtA('https://www.anzctr.org.au/TrialSearch.aspx?searchTxt=' + actrn, full);
    if(isrctn) return mkExtA('https://www.isrctn.com/ISRCTN' + isrctn, full);
    if(ctr) return mkExtA('https://www.chinadrugtrials.org.cn/clinicaltrials.searchlist.html', full);
    if(euct){
      const mC = /\\d{4}-\\d{6}-\\d{2}(?:-\\d{2})?/.exec(euct);
      if(/^EUCT(?!R)/i.test(euct) && mC) return mkExtA('https://euclinicaltrials.eu/search-for-clinical-trials/?lang=en&EUCT=' + encodeURIComponent(mC[0]), full);
      const mEu = /\\d{4}-\\d{6}-\\d{2}/.exec(euct);
      return mkExtA('https://www.clinicaltrialsregister.eu/ctr-search/search?query=' + encodeURIComponent(mEu ? mEu[0] : euct), full);
    }
    if(jrct) return mkExtA('https://jrct.mhlw.go.jp/en-latest-detail/' + jrct, full);
    if(ictrp){
      if(ictrp.startsWith('DRKS')) return mkExtA('https://drks.de/search/en/trial/' + ictrp, full);
      return mkExtA('https://trialsearch.who.int/Trial2.aspx?TrialID=' + ictrp, full);
    }
    if(pat) return mkExtA('https://patents.google.com/patent/' + pat, full);
    if(pdbPref || pdbBare) return mkExtA('https://www.rcsb.org/structure/' + (pdbPref || pdbBare), full);
    if(chembl){
      if(chembl === 'CHEMBL1741221') return mkExtA('https://www.ebi.ac.uk/chembl/explore/target/' + chembl, full);
      if(CHEMBL_COMPOUNDS.has(chembl)) return mkExtA('https://www.ebi.ac.uk/chembl/explore/compound/' + chembl, full);
      return mkExtA('https://www.ebi.ac.uk/chembl/g/#search_results/all/query=' + chembl, full);
    }
    if(cid) return mkExtA('https://pubchem.ncbi.nlm.nih.gov/compound/' + cid, full);
    if(ens){
      const kind = ens.startsWith('ENST') ? 'Transcript/Summary?t=' : 'Gene/Summary?g=';
      return mkExtA('https://www.ensembl.org/Homo_sapiens/' + kind + ens, full);
    }
    if(hgnc) return mkExtA('https://www.genenames.org/data/gene-symbol-report/#!/hgnc_id/HGNC:' + hgnc, full);
    if(mgi) return mkExtA('https://www.informatics.jax.org/marker/MGI:' + mgi, full);
    if(omim) return mkExtA('https://www.omim.org/entry/' + omim, full);
    if(af) return mkExtA('https://alphafold.ebi.ac.uk/entry/' + af, full);
    if(uniprot) return mkExtA('https://www.uniprot.org/uniprotkb/' + uniprot.split('-')[0] + '/entry', full);
    if(gnomad){
      let gid = GENE_ENSG[geneCtx] || '';
      const srcStr = String(wholeStr || ''), pos = Number(offset || 0);
      const aft = srcStr.slice(pos + full.length, pos + full.length + 34);
      const mAft = /^\\s+(?:MANE(?:\\s+Select)?\\s+)?([A-Z][A-Z0-9]{2,9}|C\\d+orf\\d+)\\b/.exec(aft);
      if(mAft && GENE_ENSG[mAft[1].toUpperCase()]) gid = GENE_ENSG[mAft[1].toUpperCase()];
      else {
        const preWin = srcStr.slice(Math.max(0, pos - 120), pos);
        const sentPre = preWin.slice(Math.max(preWin.lastIndexOf('. '), preWin.lastIndexOf('\\n')) + 1);
        const mEnsg = /\\b(ENSG\\d{11})\\b(?![\\s\\S]*\\bENSG\\d{11}\\b)/.exec(sentPre);
        if(mEnsg) gid = mEnsg[1];
        else {
          const gSyms = sentPre.match(/\\b(?:[A-Z][A-Z0-9]{2,9}|C\\d+orf\\d+)\\b/g) || [];
          for(let gi = gSyms.length - 1; gi >= 0; gi--){
            const gk = gSyms[gi].toUpperCase();
            if(GENE_ENSG[gk]){ gid = GENE_ENSG[gk]; break; }
          }
        }
      }
      const gUrl = gid ? ('https://gnomad.broadinstitute.org/gene/' + gid + '?dataset=gnomad_r4') : 'https://gnomad.broadinstitute.org/';
      return mkExtA(gUrl, full);
    }
    if(gcst) return mkExtA('https://www.ebi.ac.uk/gwas/studies/' + gcst, full);
    if(gse) return mkExtA('https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=' + gse, full);
    if(pxd) return mkExtA('https://proteomecentral.proteomexchange.org/cgi/GetDataset?ID=' + pxd, full);
    if(prjna) return mkExtA('https://www.ncbi.nlm.nih.gov/bioproject/' + prjna, full);
    if(syn) return mkExtA('https://www.synapse.org/Synapse:' + syn, full);
    if(rsid) return mkExtA('https://www.ncbi.nlm.nih.gov/snp/' + rsid, full);
    if(mmc) return mkExtA('https://ars.els-cdn.com/content/image/1-s2.0-S1934590923001352-' + mmc, full);
    return full;
  });
}
const GLOSSARY_ABBR = {
  'CLSI EP09c': 'Clinical and Laboratory Standards Institute guideline for method-comparison and bias estimation across assays',
  'ALSFRS-R': 'ALS Functional Rating Scale - Revised (0-48 clinical motor function score)',
  'TT-SICI': 'Threshold-tracking short-interval intracortical inhibition (transcranial magnetic stimulation measure of cortical motor inhibition)',
  'LOEUF': 'Loss-of-function observed/expected upper-bound fraction (gnomAD gene intolerance; <0.60 in gnomAD v4.1 and <0.35 in legacy v2.1 indicate strong constraint)',
  'Kp,uu': 'Unbound brain-to-plasma partition coefficient (ratio of free CNS to free plasma drug exposure)',
  'Kpuu': 'Unbound brain-to-plasma partition coefficient (ratio of free CNS to free plasma drug exposure)',
  'NDEV': 'Neuron-derived extracellular vesicle isolated from CSF or blood for CNS target engagement',
  'BEXi': 'Base-exchange inhibitor (orthosteric SARM1 prodrug that forms an NAD-mimetic adduct)',
  'SDTC': 'Strength-duration time constant (peripheral axonal excitability measure of persistent Na+ conductance)',
  'SICI': 'Short-interval intracortical inhibition (transcranial magnetic stimulation measure of cortical inhibition)',
  'dPSI': 'Change in Percent Spliced In (difference in exon/junction inclusion fraction between conditions)',
  '\u0394PSI': 'Change in Percent Spliced In (difference in exon/junction inclusion fraction between conditions)',
  'CAFS': 'Combined Assessment of Function and Survival (joint clinical rank endpoint in ALS trials)',
  'TSDR': 'Treg-specific demethylated region (epigenetic FOXP3 stability marker in regulatory T cells)',
  'A3SS': 'Alternative 3-prime splice site',
  'MUNE': 'Motor unit number estimation (electrophysiological measure of surviving motor units)',
  'CMAP': 'Compound muscle action potential (distal motor nerve output amplitude)',
  'pNfH': 'Phosphorylated neurofilament heavy chain (axonal injury biofluid biomarker)',
  'sST2': 'Soluble ST2 (secreted decoy isoform of IL1RL1 that sequesters IL-33)',
  'ST2L': 'Transmembrane ST2L (signaling IL-33 receptor isoform on regulatory T cells and glia)',
  'NMD': 'Nonsense-mediated mRNA decay (cellular surveillance pathway degrading mRNAs that carry an early stop codon)',
  'EJC': 'Exon junction complex (protein mark deposited ~20-24 nt upstream of splice junctions that triggers nonsense-mediated mRNA decay)',
  'PTC': 'Premature termination codon (early stop codon causing protein truncation or mRNA decay)',
  'SSO': 'Splice-switching oligonucleotide (steric-blocking antisense oligo that redirects pre-mRNA splicing without RNA cleavage)',
  'ASO': 'Antisense oligonucleotide',
  'pLI': 'Probability of being loss-of-function intolerant (gnomAD metric; 0.90 or higher indicates strong haploinsufficiency constraint)',
  'ISE': 'Intronic splicing enhancer (cis-regulatory motif promoting exon inclusion)',
  'ISS': 'Intronic splicing silencer (cis-regulatory motif repressing exon inclusion)',
  'IPA': 'Intronic polyadenylation (premature cleavage and polyadenylation inside an intron)',
  'PAS': 'Polyadenylation signal (hexamer such as AATAAA directing transcript cleavage)',
  'DSE': 'Downstream sequence element (GU/U-rich motif downstream of a polyadenylation site)',
  'ALE': 'Alternative last exon (cryptic or alternative terminal exon ending a transcript)',
  'LSV': 'Local splicing variation (set of alternative splice junctions sharing a reference exon in splicing quantification)',
  'AVI': 'AlphaGenome Variant Impact score (in silico regulatory/splicing perturbation metric)',
  'MWC': 'Monod-Wyman-Changeux concerted allosteric model (applied here to the 8-protomer SARM1 octamer)',
  'DRF': 'Dose-range-finding study phase',
  'OLE': 'Open-label extension study phase',
  'DRR': 'Disease Rate Ratio (Bayesian primary progression ratio in HEALEY ALS platform trials)',
  'DIA': 'Data-independent acquisition mass spectrometry proteomics',
  'PRM': 'Parallel reaction monitoring (targeted quantitative mass spectrometry assay)',
  'LIR': 'LC3-interacting region (autophagy receptor binding motif)',
  'NfL': 'Neurofilament light chain (axonal injury biofluid biomarker)',
  'VTE': 'Venous thromboembolism (deep-vein thrombosis or pulmonary embolism)',
  'FVC': 'Forced vital capacity (respiratory spirometry metric)',
  'SVC': 'Slow vital capacity (respiratory lung-volume measure tracked in ALS clinical trials)',
  'HHD': 'Hand-held dynamometry (quantitative limb muscle-strength measurement)',
  'FEV1/FVC': 'Ratio of forced expiratory volume in 1 second to forced vital capacity (spirometry ratio detecting obstructive airway narrowing rather than restrictive ALS respiratory muscle weakness)',
  'FEV1': 'Forced expiratory volume in 1 second (spirometry volume reduced in both obstructive airway disease and restrictive respiratory weakness)',
  'ETCO2': 'End-tidal carbon dioxide (exhaled CO2 marker of ventilatory sufficiency)',
  'LSM': 'Least-squares mean (covariate-adjusted treatment-arm mean from a mixed model)',
  'ITT': 'Intention-to-treat (clinical trial analysis including all randomized participants in their assigned arm)',
  'SAP': 'Statistical Analysis Plan (prespecified clinical trial analysis protocol)',
  'NRTI': 'Nucleoside/nucleotide reverse transcriptase inhibitor (antiretroviral drug class blocking viral or retrotransposon cDNA synthesis)',
  'TAF': 'Tenofovir alafenamide (prodrug nucleotide reverse transcriptase inhibitor with low CNS penetration)',
  'HML-2': 'Human endogenous retrovirus-K HML-2 subfamily (endogenous retroviral elements occasionally derepressed in ALS)',
  'L1HS': 'Human-specific LINE-1 retrotransposon subfamily (autonomous mobile DNA element repressed by nuclear TDP-43)',
  'ORF1p': 'LINE-1 open reading frame 1 RNA-binding protein (marker of retrotransposon translation)',
  'ORF2p': 'LINE-1 open reading frame 2 endonuclease and reverse transcriptase protein',
  'ISR': 'Integrated stress response (cellular pathway that pauses general protein synthesis via eIF2alpha phosphorylation)',
  'eIF2B': 'Eukaryotic translation initiation factor 2B (guanine nucleotide exchange factor that releases the integrated stress response)',
  'cADPR': 'Cyclic ADP-ribose (enzymatic product of SARM1 NADase activity used as a target-engagement biomarker)',
  'GLAST': 'Glutamate-aspartate transporter EAAT1 (astrocyte surface marker used to enrich astrocyte-derived extracellular vesicles)',
  'ACSA-1': 'Astrocyte cell surface antigen-1 (antibody epitope targeting astrocytic GLAST/EAAT1 for vesicle capture)',
  'tSTMN2': 'Truncated STMN2 mRNA (cryptic exon-2a transcript produced upon nuclear TDP-43 loss)',
  'pTDP-43': 'Phosphorylated TDP-43 (pathological Ser409/410-phosphorylated protein aggregates in ALS/FTD)',
  'GFAP': 'Glial fibrillary acidic protein (astrocyte reactivity and injury biomarker in CSF and blood)',
  'CRISPRi': 'CRISPR interference (catalytically dead Cas9 repression of a gene promoter without cutting DNA)',
  'CRISPRa': 'CRISPR activation (catalytically dead Cas9 transcriptional activation of a gene promoter)',
  'scFv': 'Single-chain variable fragment (compact engineered antibody binding domain lacking an Fc tail)',
  'LRT': 'Likelihood-ratio test (statistical comparison of nested models by log-likelihood difference)',
  'EEVD': 'C-terminal glutamate-glutamate-valine-aspartate motif on HSP70/HSP90 that binds TPR co-chaperones',
  'NBD': 'Nucleotide-binding domain (ATPase catalytic domain of HSP70 chaperones)',
  'LUBAC': 'Linear ubiquitin chain assembly complex (E3 ligase complex regulating NF-kB and cell-death signaling)',
  'NACHT': 'Central nucleotide-binding and oligomerization ATPase domain of NLR inflammasome sensors such as NLRP3',
  'dHMN2': 'Distal hereditary motor neuropathy type 2 (Mendelian motor-neuron neuropathy linked to recessive SIGMAR1 ALS16/dHMN2 and HSPB8/HSPB1/HSPB3 dHMN2A-C variants)',
  'dHMN5': 'Distal hereditary motor neuropathy type 5 / DSMA5 (autosomal recessive motor neuropathy linked to DNAJB2 loss of function, OMIM 614881)',
  'LCA9': 'Leber congenital amaurosis type 9 (recessive childhood retinal degeneration caused by biallelic NMNAT1 loss of function)',
  'HLE': 'Half-life-extended (engineered biologic modified for slower clearance or longer CNS residence)',
  'L2G': 'Open Targets Locus-to-Gene score (machine-learning probability linking a genome-wide association locus to a causal gene)',
  'EEJ': 'Exon-exon junction (boundary between two spliced exons in mature mRNA)',
  'LLOQ': 'Lower limit of quantification (lowest analyte concentration measured with acceptable accuracy and precision)',
  'BH-FDR': 'Benjamini-Hochberg false discovery rate (multiple-testing adjusted q-value controlling expected false positives)',
  'PP.H1': 'Colocalization posterior probability H1 (probability that a genetic signal exists for Trait 1/QTL only, with no GWAS signal at the locus)',
  'PP.H3': 'Colocalization posterior probability that GWAS and QTL signals are driven by two distinct causal variants in the same locus',
  'LATE-NC': 'Limbic-predominant age-related TDP-43 encephalopathy neuropathological change',
  'HC3': 'Heteroskedasticity-consistent covariance estimator (jackknife-like robust standard error adjustment for unequal variance in small samples)',
  'MWU': 'Mann-Whitney U non-parametric rank-sum test',
  'NPX': 'Normalized Protein eXpression (Olink log2-scale relative protein abundance unit)',
  'mNETT': 'Modified Nerve Excitability Threshold Tracking (peripheral motor-nerve excitability assay for Kv7 target engagement)',
  'RMT': 'Resting motor threshold (minimum transcranial magnetic stimulation intensity evoking a motor response)',
  'ISI': 'Interstimulus interval (delay in milliseconds between paired transcranial magnetic stimulation pulses)',
  'LCM': 'Laser-capture microdissection (microscope-guided isolation of specific cells such as spinal motor neurons from tissue sections)',
  'ONT': 'Oxford Nanopore Technologies long-read sequencing',
  'MEA': 'Multi-electrode array (extracellular recording grid measuring spontaneous electrical firing of cultured neurons)',
  'mEPSC': 'Miniature excitatory postsynaptic current (spontaneous single-vesicle synaptic release event)',
  'eEPSC': 'Evoked excitatory postsynaptic current (action-potential-triggered synaptic release event)',
  'KIM-1': 'Kidney injury molecule-1 (urinary biomarker of renal proximal tubular toxicity)',
  'LNA': 'Locked nucleic acid (high-affinity bridged-ribose antisense oligonucleotide chemistry)',
  'PMO': 'Phosphorodiamidate morpholino oligomer (charge-neutral steric-blocking splice-switching oligonucleotide chemistry)',
  'DEE7': 'Developmental and epileptic encephalopathy type 7 (severe neonatal epilepsy caused by KCNQ2 loss-of-function variants)',
  'DDI': 'Drug-drug interaction (pharmacokinetic or pharmacodynamic interaction between co-administered drugs)',
  'cis-pQTL': 'Cis-acting protein quantitative trait locus (genetic variant near a gene that alters its encoded protein abundance)',
  'LOQ': 'Limit of quantification (lowest analyte concentration reliably quantified by an assay)',
  'MDE80': 'Minimum detectable effect at 80% statistical power (smallest true effect size a study can reliably detect)',
  'HBD': 'Hydrogen-bond donor count (medicinal chemistry descriptor affecting blood-brain barrier permeability)',
  'BCH': 'BNIP2 and Cdc42GAP homology domain (lipid/GTPase-binding domain inside PRUNE2)',
  'VSD': 'Voltage-sensing domain (transmembrane segments S1-S4 governing voltage-gated ion channel opening)',
  'Teff': 'Effector T cell (pro-inflammatory T-lymphocyte subset balanced against regulatory T cells)',
  'AQUA': 'Absolute Quantification heavy-isotope-labeled synthetic peptide standard for targeted mass spectrometry',
  'QSM': 'Quantitative susceptibility mapping (MRI contrast separating paramagnetic iron from diamagnetic myelin)',
  'CST': 'Corticospinal tract (upper motor neuron white-matter projection from motor cortex to spinal cord)',
  'SASA': 'Solvent-accessible surface area (protein surface exposed to solvent, in square angstroms)',
  'FANS-seq': 'Fluorescence-activated nuclear sorting followed by RNA sequencing (isolates TDP-43-depleted vs. intact neuronal nuclei)',
  'pQTL': 'Protein quantitative trait locus (genetic variant associated with protein abundance)',
  'eQTL': 'Expression quantitative trait locus (genetic variant associated with mRNA expression)',
  'sQTL': 'Splicing quantitative trait locus (genetic variant associated with RNA splicing)',
  'BCSFB': 'Blood-cerebrospinal fluid barrier (choroid plexus epithelial barrier separating blood from CSF)',
  'BD-tau': 'Brain-derived tau (CNS-enriched tau isoform measured in blood or CSF)',
  'ERO': 'Independent regimen-only comparator (excluding shared platform placebo participants)',
  'GMR': 'Geometric mean ratio (ratio of geometric mean biomarker concentrations between treatment and control arms)',
  'PTV': 'Protein-truncating variant (nonsense, frameshift, or canonical splice-site loss-of-function variant)',
  'URV': 'Ultra-rare variant (genetic variant at very low population allele frequency, typically below 0.01%)',
  'pLDDT': 'Predicted local distance difference test (AlphaFold per-residue structural confidence score from 0 to 100)',
  'IFNAR': 'Type I interferon alpha/beta receptor (IFNAR1/IFNAR2 signaling complex)',
  'JH2': 'Janus kinase pseudokinase domain (allosteric regulatory domain targeted by selective TYK2 inhibitors)',
  'cART': 'Combination antiretroviral therapy',
  'TPSA': 'Topological polar surface area (medicinal chemistry predictor of membrane and blood-brain barrier permeability)',
  'CNS MPO': 'Central Nervous System Multiparameter Optimization score (0-6 physicochemical blood-brain barrier predictor)',
  'PAINS': 'Pan-assay interference compounds (chemical substructures prone to nonspecific biochemical assay artifacts)',
  'SOMAscan': 'Aptamer-based multiplexed affinity proteomics platform',
  'Olink': 'Proximity extension assay (PEA) antibody-based multiplexed proteomics platform',
  'TMTpro': 'Tandem Mass Tag pro (isobaric multiplexed quantitative mass spectrometry proteomics)',
  'PP.H4': 'Colocalization posterior probability H4 (probability that two traits share the same causal genetic variant)',
  'HEIDI': 'Heterogeneity in dependent instruments test (genetic filter distinguishing shared causal variants from linkage confounding)',
  'ssAAV': 'Single-stranded adeno-associated virus gene-delivery vector (~4.7 kb packaging capacity)',
  'scAAV': 'Self-complementary adeno-associated virus gene-delivery vector (~2.2 kb packaging capacity)',
  'DRG': 'Dorsal root ganglion (sensory nerve cell cluster susceptible to intrathecal ASO and AAV toxicity)',
  'CrI': 'Credible interval (Bayesian uncertainty interval around a posterior parameter estimate)',
  'SAE': 'Serious adverse event (clinical safety event causing hospitalization, disability, or life-threatening harm)',
  'BBB': 'Blood-brain barrier (tight endothelial barrier restricting drug entry from blood into brain parenchyma)',
  'PMI': 'Postmortem interval (hours elapsed between death and brain or spinal cord tissue preservation)',
  'TPR': 'Tetratricopeptide repeat (helical protein-interaction domain mediating chaperone client binding)',
  'TRICALS': 'Treatment Research Initiative to Cure ALS (European clinical trial consortium and prognostic risk model)',
  'NIV': 'Non-invasive ventilation (respiratory support milestone tracked in ALS survival trials)',
  'FcRn': 'Neonatal Fc receptor (antibody recycling receptor that prolongs IgG half-life and mediates CNS efflux)',
  'CIPN': 'Chemotherapy-induced peripheral neuropathy (peripheral axonopathy clinical model)',
  'SAD/MAD': 'Single-ascending-dose / multiple-ascending-dose Phase 1 clinical pharmacology study',
  'RRM': 'RNA recognition motif (canonical RNA-binding protein domain)',
  'NDE': 'Neuron-derived exosome / extracellular vesicle',
  'COMT': 'Catechol-O-methyltransferase (enzyme that metabolizes catecholamines and catechol-containing small molecules)',
  'ADEV': 'Astrocyte-derived extracellular vesicle isolated from plasma or CSF',
  'LOCF': 'Last observation carried forward (missing-data imputation method vulnerable to bias under high trial attrition)',
  'PWAS': 'Proteome-wide association study (integrating genetic protein-level weights with genome-wide association summary statistics)',
  'SMR': 'Summary-data-based Mendelian randomization (integrates expression/protein quantitative trait and genome-wide association statistics to test shared genetic effects)',
  'PMR-Egger': 'Probabilistic Mendelian randomization with Egger pleiotropy adjustment',
  'RUVg': 'Remove Unwanted Variation using negative-control genes (latent technical batch factor adjustment)',
  'LLPS': 'Liquid-liquid phase separation (biomolecular condensate assembly, as seen in TDP-43 low-complexity domains)',
  'MR': 'Mendelian randomization (genetic instrumental-variable inference for exposure-disease causality)',
  'IVW': 'Inverse-variance weighted Mendelian randomization estimator across independent genetic instruments',
  'mQTL': 'DNA methylation quantitative trait locus (genetic variant associated with CpG methylation)',
  'TMT': 'Tandem Mass Tag (isobaric multiplexed quantitative mass spectrometry proteomics)',
  'CASA': 'Chaperone-assisted selective autophagy (HSP70-BAG3-HSPB8-STUB1 protein clearance complex)',
  'GCEP': 'ClinGen Gene Curation Expert Panel (standardized clinical gene-disease validity classification)',
  'DLPFC': 'Dorsolateral prefrontal cortex (frontal cortical brain region profiled in postmortem proteomics/RNA-seq)',
  'i3LMN': 'Integrated, inducible, and isogenic lower motor neuron differentiated from human iPSCs',
  'ASU': 'Asymmetric unit (minimal repeating coordinate unit inside a protein crystal structure)',
  'PCD': 'Primary completion date (planned date of final primary-outcome data collection in a clinical trial)',
  'EAP': 'Expanded access program (compassionate-use clinical cohort outside a randomized controlled trial)',
  'LoD': 'Limit of detection (lowest analyte level reliably distinguished from assay background)',
  'mITT': 'Modified intention-to-treat analysis population (randomized participants meeting prespecified post-randomization criteria)',
  'PONPC': '1-palmitoyl-2-(9-oxononanoyl)-sn-glycero-3-phosphocholine (bioactive oxidized phospholipid species)',
  'PC-OxPL': 'Phosphocholine-containing oxidized phospholipids (pro-inflammatory lipid peroxidation products)',
  'PUFA': 'Polyunsaturated fatty acid (omega-3/omega-6 membrane lipid with dual neuronal-support and peroxidation roles)',
  'TSS': 'Transcription start site (genomic position where RNA transcription begins; target site for gene activation or repression screens)',
  'RMSD': 'Root-mean-square deviation (3D structural distance in Angstroms between aligned atomic coordinates)',
  'ISG': 'Interferon-stimulated gene (transcriptional response gene downstream of interferon signaling)',
  'LRR': 'Leucine-rich repeat (curved solenoid protein-interaction domain, as in CFAP410/C21orf2)',
  'FANS': 'Fluorescence-activated nuclei sorting (isolation of lineage-specific neuronal or glial nuclei from brain tissue)',
  'FWER': 'Family-wise error rate (strict multiple-testing correction controlling the probability of any single false positive)',
  'TMT-MS3': 'Tandem Mass Tag MS3 synchronous precursor selection mass spectrometry (reduces MS2 ratio compression)',
  'IAM': 'Iodoacetamide (thiol-alkylating reagent used to cap free reduced cysteine residues in redox proteomics)',
  'NEM': 'N-ethylmaleimide (thiol-alkylating reagent used to trap free glutathione or label post-reduction cysteines)',
  'GSH': 'Reduced glutathione (primary intracellular and CSF thiol antioxidant)',
  'GSSG': 'Oxidized glutathione disulfide (oxidized dimer of two glutathione molecules)',
  'GSR': 'Glutathione reductase (NADPH-dependent enzyme recycling oxidized GSSG back to reduced GSH)',
  'PPP': 'Pentose phosphate pathway (metabolic shunt generating NADPH to sustain neuronal glutathione recycling)',
  'UKB-PPP': 'UK Biobank Pharma Proteomics Project (large-scale population plasma Olink proteomics cohort)',
  'MRP1': 'Multidrug resistance-associated protein 1 / ABCC1 (astrocytic transporter exporting glutathione and GSSG)',
  'SCF': 'Skp1-Cullin-F-box ubiquitin E3 ligase complex (e.g., SCF-FBXO3 targeting CFAP410 and NEK1)',
  'DDR': 'DNA damage response (homologous recombination and repair signaling pathway linked to NEK1/CFAP410)',
  'MAF': 'Minor allele frequency (frequency of the less common allele in a population)',
  'FAS': 'Full Analysis Set (prespecified primary clinical trial efficacy population)',
  'MMRM': 'Mixed model for repeated measures (longitudinal clinical trial estimator handling missing visits under missing-at-random assumptions)',
  'CASM': 'Conjugation of ATG8 to single membranes (non-canonical endolysosomal stress lipidation pathway triggered by PIKfyve inhibition)',
  'DRIP-seq': 'DNA-RNA immunoprecipitation sequencing (genome-wide mapping of RNA-DNA hybrid R-loop structures using the S9.6 antibody)',
  'PRM-MS': 'Parallel reaction monitoring mass spectrometry (targeted high-resolution quantitative proteomics assay)',
  'ECLIA': 'Electrochemiluminescence immunoassay (automated clinical-chemistry immunoassay platform such as Roche Elecsys)',
  'SuSiE': 'Sum of Single Effects statistical fine-mapping method estimating causal-variant credible sets',
  'MaxEntScan': 'Maximum-entropy splice-site scoring algorithm quantifying 5-prime and 3-prime splice motif strength',
  'COJO': 'Conditional and joint GWAS analysis separating independent genetic signals within a locus',
  'eCLIP': 'Enhanced crosslinking and immunoprecipitation sequencing mapping direct RNA-binding protein footprints on transcripts',
  'phyloP': 'Phylogenetic p-value score measuring nucleotide-level evolutionary conservation across vertebrate genomes',
  'ddPCR': 'Droplet digital PCR (partitioned absolute nucleic-acid quantification assay)',
  'TIRF': 'Total internal reflection fluorescence microscopy (high-sensitivity single-molecule/membrane imaging)',
  'NMJ': 'Neuromuscular junction (synaptic connection between motor-neuron axon terminal and skeletal muscle fiber)',
  'FTO': 'Freedom to operate (intellectual-property clearance assessment against active patent claims)',
  'ROR': 'Reporting odds ratio (pharmacovigilance disproportionality metric in spontaneous adverse-event databases)',
  'SPL': 'Structured Product Labeling (official FDA prescription drug label archive)',
  'PheWAS': 'Phenome-wide association study testing a genetic locus or variant across hundreds of clinical phenotypes',
  'FAERS': 'FDA Adverse Event Reporting System (post-marketing spontaneous pharmacovigilance database)',
  'ipSAE': 'Interaction prediction score from aligned errors (PAE-weighted inter-chain AlphaFold interface confidence metric)',
  'ipTM': 'Interface predicted template modeling score (0-to-1 AlphaFold multimer inter-chain packing confidence)',
  'PAE': 'Predicted aligned error (expected inter-residue position error in angstroms from AlphaFold models)',
  'WRC': 'WAVE regulatory complex (pentameric CYFIP2/NCKAP1/WASF1/ABI/BRK1 actin-nucleation assembly)',
  'iMGL': 'Induced pluripotent stem cell-derived microglia-like cells',
  'DILI': 'Drug-induced liver injury (clinical hepatotoxicity endpoint)',
  'TDC': 'Therapeutics Data Commons (public machine-learning benchmark suite for ADMET and drug-property datasets)',
  'AUROC': 'Area under the receiver operating characteristic curve (0.50 random to 1.00 perfect discrimination)',
  'txrev': 'Transcript-usage quantitative trait locus quantification (txrevise exon/promoter/3-prime-end event ratios)',
  'BF16': 'Brain floating-point 16-bit numeric precision used in foundation-model inference',
  'nBAF': 'Neuron-specific BRG1/BRM-associated factor (SWI/SNF) chromatin-remodeling complex incorporating ACTL6B (BAF53b) in post-mitotic neurons',
  'DEE76': 'Developmental and epileptic encephalopathy 76 (autosomal-recessive biallelic ACTL6B loss-of-function syndrome; Bell 2019)',
  'IDDCA': 'Intellectual developmental disorder with severe speech and ambulation defects (autosomal-dominant heterozygous ACTL6B missense syndrome; Bell 2019)',
  'SLAM-seq': 'Thiol(SH)-linked alkylation for the metabolic sequencing of RNA (4-thiouridine pulse-labeling assay distinguishing newly synthesized vs. total RNA)',
  'i3N': 'Human iPSC-derived inducible Neurogenin-2 (i3Neuron) cortical-like neuronal model',
  'adjOR': 'Covariate-adjusted odds ratio from multivariable logistic regression',
  'IHC': 'Immunohistochemistry (antibody-based spatial protein detection in fixed tissue sections)',
};
const GLOSSARY_PLURAL_OK = new Set([
  'cis-pQTL','pQTL','eQTL','sQTL','mQTL','ADEV','NDEV','NDE','ASO','SSO','SAE','ISG','PTV','URV','PTC','LSV','PAS','ISE','ISS','ALE','PUFA','i3LMN','NRTI','EEJ','mEPSC','eEPSC','LRR'
]);
const GLOSSARY_RE = new RegExp(
  '(?<![A-Za-z0-9_])(?:' +
  Object.keys(GLOSSARY_ABBR)
    .sort((a,b) => b.length - a.length)
    .map(k => {
      const escK = k.replace(/[.*+?^${}()|[\\]\\\\]/g, ch => '\\\\' + ch) + (GLOSSARY_PLURAL_OK.has(k) ? 's?' : '');
      return k === 'MR' ? '(?<!-)MR(?!-)' : (k === 'CST' ? 'CST(?!-\\\\d)' : (k === 'FANS' ? '(?<!Flecainide\\\\s)(?<!flecainide\\\\s)(?<!Flecainide\\\\s\\\\()(?<!flecainide\\\\s\\\\()FANS(?!\\\\s+(?:PMID:26844270|Park\\\\b))' : escK));
    })
    .join('|') +
  ')(?![A-Za-z0-9_])',
  'g'
);
function annotateAcronyms(html, inInteractive=false){
  if(!html) return '';
  const seen = new Set();
  const parts = String(html).split(/(<a\\b[^>]*>[\\s\\S]*?<\\/a>|<[^>]+>)/g);
  for(let i = 0; i < parts.length; i++){
    if(!parts[i] || parts[i][0] === '<') continue;
    parts[i] = parts[i].replace(GLOSSARY_RE, m => {
      const base = GLOSSARY_ABBR[m] ? m : ((m.endsWith('s') && GLOSSARY_PLURAL_OK.has(m.slice(0, -1))) ? m.slice(0, -1) : m);
      const k = (base === 'Kpuu') ? 'Kp,uu' : (base === '\u0394PSI' ? 'dPSI' : (base === 'ISGs' ? 'ISG' : base));
      const def = GLOSSARY_ABBR[base] || GLOSSARY_ABBR[k];
      if(!def || seen.has(k)) return m;
      seen.add(k);
      if(inInteractive){
        return '<abbr title="' + esc(def) + '" class="underline decoration-dotted underline-offset-2">' + m + '</abbr>';
      }
      return '<abbr title="' + esc(def) + '" tabindex="0" class="cursor-help underline decoration-dotted underline-offset-2">' + m + '</abbr>';
    });
  }
  return parts.join('');
}
function escLink(rawStr, geneCtx){ return annotateAcronyms(linkifyAcc(esc(String(rawStr ?? '').replace(/->/g, '\u2192')), geneCtx)); }
function fmtVis(s){
  return esc(String(s || '')
    .replace(/(\\d)A\\b/g, (_, d) => d + ' \u00c5')
    .replace(/->/g, '\u2192')
    .replace(/<=/g, '\u2264')
    .replace(/>=/g, '\u2265'));
}
function linkifyCisFlags(rawFlags){
  if(!rawFlags || rawFlags === 'NONE') return '<span class="text-[var(--muted-foreground)]">None</span>';
  return esc(rawFlags).replace(/\\b([A-Z0-9]{2,10})\\(/g, (m, g) => {
    const gid = GENE_ENSG[g];
    return gid ? (mkExtA('https://gnomad.broadinstitute.org/gene/' + gid + '?dataset=gnomad_r4', g) + '(') : m;
  });
}
function genePortalPills(symOrId){
  const gid = GENE_ENSG[symOrId];
  if(!gid) return '';
  return `${mkExtA('https://www.ensembl.org/Homo_sapiens/Gene/Summary?g='+gid, 'Ensembl')} &middot; ${mkExtA('https://gnomad.broadinstitute.org/gene/'+gid+'?dataset=gnomad_r4', 'gnomAD v4')}`;
}

const VALID_SUB_IDS = new Set([
  'EALS-014.1','EALS-014.2','EALS-015.1','EALS-015.2',
  'EALS-017.1','EALS-017.2','EALS-017.3','EALS-017.4',
  'EALS-018.1','EALS-018.2','EALS-018.3','EALS-018.4',
  'EALS-023.1','EALS-023.2','EALS-023.3','EALS-023.4','EALS-023.5','EALS-023.6'
]);
function padEals(n){ return 'EALS-' + String(Number(n)).padStart(3, '0'); }
function normSlugJs(s){ return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, ''); }
function normQueryJs(qRaw){ return String(qRaw || '').trim().toLowerCase().replace(/\\b(eals|ea)\\s+(0*\\d)/g, (_, a, b) => a + '-' + b); }

function parseIdTokenJs(rawTok){
  const tk = String(rawTok || '').trim().toLowerCase();
  if(!tk) return null;
  const mRk = /^#([1-9]\\d*)$/.exec(tk);
  if(mRk && typeof DATA_PORT !== 'undefined'){
    const hit = DATA_PORT.find(x => x.rk === Number(mRk[1]));
    if(hit) return {id: hit.id, sub: '', kind: 'rank'};
  }
  const mEa = /^(?:eals|ea)[-_ ]?0*([1-9]\\d*)(?:[.-]([1-9]))?$/.exec(tk);
  if(mEa){
    const par = padEals(mEa[1]);
    if(typeof DATA_PORT !== 'undefined' && !DATA_PORT.some(x => x.id === par)) return null;
    const sub = mEa[2] ? (par + '.' + mEa[2]) : '';
    if(sub && !VALID_SUB_IDS.has(sub)) return null;
    return {id: par, sub: sub, kind: 'eals'};
  }
  const mPad = /^0(\\d{2,})(?:[.]([1-9]))?$/.exec(tk);
  if(mPad){
    const num = Number(mPad[1]);
    if(num < 1) return null;
    const par = padEals(num);
    if(typeof DATA_PORT !== 'undefined' && !DATA_PORT.some(x => x.id === par)) return null;
    const sub = mPad[2] ? (par + '.' + mPad[2]) : '';
    if(sub && !VALID_SUB_IDS.has(sub)) return null;
    return {id: par, sub: sub, kind: 'eals'};
  }
  return null;
}

function resolveCandidateId(raw){
  if(!raw) return null;
  const tok = normQueryJs(raw);
  const parsed = parseIdTokenJs(tok);
  if(parsed && (typeof DATA_PORT === 'undefined' || DATA_PORT.some(x => x.id === parsed.id))) return parsed;
  const slug = normSlugJs(tok);
  if(!slug) return null;
  if(typeof DATA_SUB !== 'undefined'){
    const snHit = DATA_SUB.find(sn => normSlugJs(sn.gene) === slug);
    if(snHit) return {id: snHit.par, sub: snHit.id, kind: 'subunit'};
  }
  if(typeof DATA_PORT !== 'undefined'){
    const pHit = DATA_PORT.find(r => normSlugJs(r.sym) === slug || normSlugJs(r.name.split('(')[0]) === slug || (r.syn || []).some(a => normSlugJs(a) === slug));
    if(pHit) return {id: pHit.id, sub: '', kind: 'slug'};
  }
  return null;
}

function matchCandidateQuery(r, qRaw, extraHay=''){
  const q = normQueryJs(qRaw);
  if(!q) return {ok: true, tier: 9, sub: ''};
  const wsLbl = (typeof WHITESPACE_META !== 'undefined' && WHITESPACE_META[r.ws]) ? WHITESPACE_META[r.ws].label : '';
  const hay = (r.id + ' ' + r.name + ' ' + (r.sym || '') + ' ' + (r.syn || []).join(' ') + ' ' + r.mod + ' ' + r.hurdles + ' ' + r.sub + ' ' + (r.crowd || '') + ' ' + wsLbl + ' ' + extraHay).toLowerCase();
  const subList = (typeof DATA_SUB !== 'undefined') ? DATA_SUB.filter(sn => sn.par === r.id) : [];
  const toks = q.split(/\\s+/).filter(Boolean);
  let bestTier = 9;
  let subHit = '';
  for(let i = 0; i < toks.length; i++){
    const tk = toks[i];
    const pTok = parseIdTokenJs(tk);
    if(pTok && pTok.id === r.id){
      bestTier = Math.min(bestTier, 1);
      if(pTok.sub) subHit = subHit || pTok.sub;
      continue;
    }
    const slug = normSlugJs(tk);
    const snMatch = slug ? subList.find(sn => normSlugJs(sn.gene) === slug) : null;
    if(snMatch) subHit = subHit || snMatch.id;
    const exactBio = (slug && (normSlugJs(r.sym) === slug || (r.syn || []).some(a => normSlugJs(a) === slug) || Boolean(snMatch))) ||
      (tk === 'c3' && r.id === 'EALS-024') || (tk === 'c4' && r.id === 'EALS-018') || (tk === 'c5' && r.id === 'EALS-047') ||
      (tk === 'c1' && r.id === 'EALS-018') || (tk === 'c9' && (hay.includes('c9orf72') || hay.includes('c9-als') || hay.includes('c9-ftd')));
    if(exactBio){ bestTier = Math.min(bestTier, 2); continue; }
    if(hay.includes(tk)){ bestTier = Math.min(bestTier, 4); continue; }
    return {ok: false, tier: 99, sub: ''};
  }
  return {ok: true, tier: bestTier, sub: subHit};
}

function queryMatchesIdOrText(idsList, qRaw, hayRaw){
  const q = normQueryJs(qRaw);
  if(!q) return true;
  const hay = String(hayRaw || '').toLowerCase();
  const toks = q.split(/\\s+/).filter(Boolean);
  return toks.every(tk => {
    if(hay.includes(tk)) return true;
    const res = resolveCandidateId(tk);
    if(!res) return false;
    if(res.sub) return idsList.some(id => id === res.sub || id === res.id);
    return idsList.some(id => id === res.id || String(id).startsWith(res.id + '.'));
  });
}

function renderCausalGrid(c, geneCtx){
  const cards = c.nodes.map((nd, i) => {
    const isLast = i === 3;
    const bdr = isLast ? 'border-[var(--success)] border-2' : 'border-[var(--border)]';
    const badge = isLast ? 'bg-[var(--success)] text-[var(--primary-foreground)]' : 'bg-[var(--content)] text-[var(--foreground)] border border-[var(--border)]';
    const stepTag = isLast ? '4 &middot; INTERVENTION' : `STEP ${i+1} &rarr;`;
    return `<div class="p-3.5 rounded-lg bg-[var(--background)] border ${bdr} flex flex-col space-y-1.5 text-xs">
      <div class="space-y-1">
        <div class="flex items-center justify-between gap-1.5">
          <span class="px-1.5 py-0.5 rounded font-mono font-bold text-xs ${badge}">${stepTag}</span>
        </div>
        <div class="font-semibold text-[var(--foreground)] leading-snug break-words">${esc(nd[0])}</div>
      </div>
      <div class="prose-body text-[var(--muted-foreground)] leading-relaxed break-words">${escLink(nd[1], geneCtx)}</div>
    </div>`;
  }).join('');
  const kind = c.callout_kind || 'CAUTION';
  const boxCls = kind === 'HAZARD' ? 'border-dashed border-[var(--error)]' : (kind === 'RATIONALE' ? 'border-[var(--primary)]' : 'border-dashed border-[var(--warning)]');
  const hdrCls = kind === 'HAZARD' ? 'text-[var(--error)]' : (kind === 'RATIONALE' ? 'text-[var(--primary)]' : 'text-[var(--warning)]');
  const icon = kind === 'HAZARD' ? '&#9888;' : (kind === 'RATIONALE' ? '&#9670;' : '&#9651;');
  const trapBody = c.trap_short
    ? `<p class="prose-body text-xs text-[var(--foreground)] leading-relaxed break-words">${escLink(c.trap_short, geneCtx)}</p>
      <details class="audit-drawer mt-2 rounded border border-[var(--card-border)] bg-[var(--card)] p-2.5">
        <summary class="audit-sum text-xs select-none"><span class="audit-tri" aria-hidden="true"></span><span class="font-mono font-semibold text-[var(--muted-foreground)]">Detailed Assay &amp; Mechanistic Trap Breakdown</span></summary>
        <div class="pt-2 mt-2 border-t border-[var(--card-border)]"><p class="prose-body text-xs text-[var(--muted-foreground)] leading-relaxed break-words">${escLink(c.trap_desc, geneCtx)}</p></div>
      </details>`
    : `<p class="prose-body text-[var(--foreground)] leading-relaxed break-words">${escLink(c.trap_desc, geneCtx)}</p>`;
  return `<div class="space-y-2.5">
    <div class="cq-4 gap-2.5">${cards}</div>
    <div class="p-3.5 rounded-lg bg-[var(--background)] border ${boxCls} space-y-1.5 text-xs">
      <div class="font-mono font-bold leading-snug ${hdrCls}">${icon} ${esc(c.trap_title)}</div>
      ${trapBody}
    </div>
  </div>`;
}

function renderEvidenceMatrix(ev, geneCtx){
  const meta = {
    log2fc: {hdr:'Effect Size: log2FC / \u0394log2CPM (-3.0 to +4.0, null = 0.0)', tL:'-3.0', tM:'0.0', tR:'+4.0', midPct:(3.0 / 7.0) * 100},
    dpsi:   {hdr:'Cryptic / Isoform Junction Shift (\u0394PSI: 0.00 to 1.00)', tL:'0.00 (Null)', tM:'0.50', tR:'1.00', midPct:50.0},
    hr:     {hdr:'Survival Hazard Ratio (Log Scale: 0.12 to 3.00, null HR = 1.00)', tL:'0.12 (Benefit)', tM:'HR=1.0', tR:'3.00', midPct:((Math.log(1.0) - Math.log(0.12)) / (Math.log(3.0) - Math.log(0.12))) * 100},
    auc:    {hdr:'Biomarker / Pathway Discrimination (ROC-AUC: 0.50 null to 1.00)', tL:'0.50 (Null)', tM:'0.75', tR:'1.00', midPct:50.0},
  };
  const mapVal = (k, v) => {
    const num = Number(v);
    if(k === 'log2fc') return Math.max(1, Math.min(99, ((Math.max(-3.0, Math.min(4.0, num)) + 3.0) / 7.0) * 100));
    if(k === 'dpsi') return Math.max(1, Math.min(99, Math.max(0.0, Math.min(1.0, num)) * 100));
    if(k === 'hr'){
      const cHr = Math.max(0.12, Math.min(3.0, num));
      return Math.max(1, Math.min(99, ((Math.log(cHr) - Math.log(0.12)) / (Math.log(3.0) - Math.log(0.12))) * 100));
    }
    return Math.max(1, Math.min(99, ((Math.max(0.5, Math.min(1.0, num)) - 0.5) / 0.5) * 100));
  };
  const clampEdge = (k, v) => {
    const num = Number(v);
    if(k === 'log2fc') return num < -3.0 ? 'L' : (num > 4.0 ? 'R' : '');
    if(k === 'dpsi') return num < 0.0 ? 'L' : (num > 1.0 ? 'R' : '');
    if(k === 'hr') return num < 0.12 ? 'L' : (num > 3.0 ? 'R' : '');
    return num < 0.5 ? 'L' : (num > 1.0 ? 'R' : '');
  };
  const toneVar = t => {
    if(t === 'clinical_benefit') return 'var(--success)';
    if(t === 'clinical_harm') return 'var(--error)';
    if(t === 'disease_gain') return 'var(--warning)';
    if(t === 'null_or_diluted') return 'var(--muted-foreground)';
    return 'var(--primary)';
  };
  const order = ['log2fc','dpsi','hr','auc'];
  let groupsHtml = '';
  order.forEach(k => {
    const sub = (ev.tracks || []).filter(r => r.kind === k);
    if(!sub.length) return;
    const zeroPct = k === 'log2fc' ? (3.0 / 7.0) * 100 : (k === 'hr' ? mapVal('hr', 1.0) : 0.0);
    const rowsHtml = sub.map(r => {
      const isPrior = r.tag === 'MODEL_PRIOR';
      const col = toneVar(r.tone || 'disease_loss');
      const ptPct = mapVal(k, r.val);
      const edge = clampEdge(k, r.val);
      const hasCi = Array.isArray(r.ci) && r.ci.length === 2;
      let spanHtml = '';
      if(hasCi){
        const ciL = mapVal(k, r.ci[0]), ciR = mapVal(k, r.ci[1]);
        const lo = Math.min(ciL, ciR), w = Math.max(0.8, Math.abs(ciR - ciL));
        spanHtml = `<div class="absolute" style="left:${lo.toFixed(1)}%;width:${w.toFixed(1)}%;top:7px;height:2px;background:${col}"></div>
          <div class="absolute" style="left:${ciL.toFixed(1)}%;top:4px;height:8px;width:1.5px;background:${col}"></div>
          <div class="absolute" style="left:${ciR.toFixed(1)}%;top:4px;height:8px;width:1.5px;background:${col}"></div>`;
      } else {
        const sL = Math.min(zeroPct, ptPct), sW = Math.max(0.8, Math.abs(ptPct - zeroPct));
        spanHtml = `<div class="absolute" style="left:${sL.toFixed(1)}%;width:${sW.toFixed(1)}%;top:7px;height:2px;background:${col};opacity:0.75"></div>`;
      }
      const isSurv = r.tone === 'compensatory_or_survivor';
      const glyph = isPrior
        ? `<div class="absolute rotate-45 bg-[var(--background)]" style="left:${ptPct.toFixed(1)}%;top:3.5px;width:9px;height:9px;margin-left:-4.5px;border:2px solid ${col}"></div>`
        : (isSurv
          ? `<div class="absolute rounded-full bg-[var(--background)]" style="left:${ptPct.toFixed(1)}%;top:3.5px;width:9px;height:9px;margin-left:-4.5px;border:2px solid ${col}"></div>`
          : `<div class="absolute rounded-full" style="left:${ptPct.toFixed(1)}%;top:3.5px;width:9px;height:9px;margin-left:-4.5px;background:${col}"></div>`);
      const edgeMark = edge === 'L'
        ? `<span class="absolute left-0 top-0 font-mono text-xs font-bold leading-snug" style="color:${col}" title="Value extends below plotted track floor">&#9664;</span>`
        : (edge === 'R' ? `<span class="absolute right-0 top-0 font-mono text-xs font-bold leading-snug" style="color:${col}" title="Value extends above plotted track ceiling">&#9654;</span>` : '');
      const survTag = r.tone === 'compensatory_or_survivor' ? '<span class="px-1 rounded border border-[var(--primary)] text-[var(--primary)] font-mono text-xs" title="Enriched in surviving residual neurons rather than causal pathogenic gain">Residual-Neuron Bias</span> ' : '';
      const pTag = isPrior ? '<span class="px-1 rounded border border-[var(--warning)] text-[var(--warning)] font-mono text-xs">Modeled</span> ' : '';
      return `<div class="py-1.5 border-b border-[var(--card-border)] last:border-b-0 space-y-1 text-xs">
        <div class="flex flex-wrap items-baseline justify-between gap-x-2 gap-y-0.5">
          <span class="font-medium text-[var(--foreground)] break-words">${escLink(r.lbl, geneCtx)}</span>
          <span class="font-mono whitespace-nowrap shrink-0">${survTag}${pTag}<strong>${fmtVis(r.stat)}</strong> <span class="text-[var(--muted-foreground)]">(${fmtVis(r.p)})</span></span>
        </div>
        <div class="relative w-full h-4 rounded bg-[var(--background)] border border-[var(--card-border)] overflow-hidden">
          <div class="absolute left-0 right-0 bg-[var(--card-border)]" style="top:7.5px;height:1px"></div>
          ${zeroPct>0.5?`<div class="absolute top-0 bottom-0 w-px bg-[var(--foreground)] opacity-45" style="left:${zeroPct.toFixed(1)}%"></div>`:''}
          ${spanHtml}${glyph}${edgeMark}
        </div>
      </div>`;
    }).join('');
    groupsHtml += `<div class="p-2.5 rounded bg-[var(--background)] border border-[var(--card-border)] space-y-1">
      <div class="font-mono text-xs font-semibold text-[var(--muted-foreground)]">${meta[k].hdr}</div>
      <div class="relative h-4 font-mono text-xs text-[var(--muted-foreground)]">
        <span class="absolute left-0 top-0">${meta[k].tL}</span>
        <span class="absolute top-0" style="left:${meta[k].midPct.toFixed(1)}%;transform:translateX(-50%)">${meta[k].tM}</span>
        <span class="absolute right-0 top-0">${meta[k].tR}</span>
      </div>
      <div>${rowsHtml}</div>
    </div>`;
  });
  const calloutList = ev.callouts || [];
  const callouts = calloutList.map(c => {
    const isP = c.tag === 'MODEL_PRIOR';
    const bdr = isP ? 'border-dashed border-[var(--warning)]' : 'border-[var(--card-border)]';
    return `<div class="p-2.5 rounded bg-[var(--background)] border ${bdr} flex flex-col justify-between gap-1 text-xs">
      <div class="text-[var(--muted-foreground)] leading-relaxed break-words">${escLink(c.lbl, geneCtx)}</div>
      <div class="flex flex-wrap items-center justify-between gap-1.5 font-mono pt-0.5">
        <span class="font-bold text-[var(--foreground)]">${fmtVis(c.stat)}</span>
        <span class="${isP?'text-[var(--warning)]':'text-[var(--muted-foreground)]'}">${isP?'Modeled &middot; ':''}${fmtVis(c.p)}</span>
      </div>
    </div>`;
  }).join('');
  const cGrid = calloutList.length === 3 ? 'grid-cols-1 sm:grid-cols-3' : 'grid-cols-1 sm:grid-cols-2';
  const leg = `<div class="space-y-1 pb-0.5 text-xs font-mono text-[var(--muted-foreground)]">
    <div class="flex flex-wrap items-center gap-x-3 gap-y-0.5">
      <span>&#9679; Empirical Data</span><span>&#9671; Modeled Estimate</span><span>&#9500;&#9472;&#9679;&#9472;&#9508; 95% CI (staged)</span><span>&#9472;&#9472;&#9679; Point stem (p/FDR)</span>
    </div>
    <div class="flex flex-wrap items-center gap-x-3 gap-y-0.5">
      <span><span style="color:var(--primary)">&#9679;</span> Loss/Down</span><span><span style="color:var(--primary)">&#9675;</span> Survivor/Comp.</span><span><span style="color:var(--warning)">&#9679;</span> Gain/Cryptic Up</span><span><span style="color:var(--success)">&#9679;</span> Benefit</span><span><span style="color:var(--error)">&#9679;</span> Harm</span><span><span style="color:var(--muted-foreground)">&#9679;</span> Null</span>
    </div>
  </div>`;
  return `<div class="space-y-2.5">${leg}${groupsHtml}${callouts?`<div class="space-y-1.5"><div class="font-mono text-xs font-semibold text-[var(--muted-foreground)]">Biophysical, Correlation &amp; Power Metrics</div><div class="grid ${cGrid} gap-2">${callouts}</div></div>`:''}</div>`;
}

function cautionSummary(c){
  if(!c) return {short: 'Caution (non-CNS hit)', badge: 'Caution &middot; Non-CNS Hit', tip: 'Non-constrained reference hybridization match (zero constrained CNS pLI >= 0.9 hits); empirical microwalk required'};
  const sp = String(c.sp || '').split('/').map(x => parseInt(x, 10) || 0);
  const pm = String(c.pm || '').split('/').map(x => parseInt(x, 10) || 0);
  const s1 = sp[1] || 0, sWob = sp[2] || 0;
  const p0 = pm[0] || 0, p1s50 = pm[1] || 0, pWob50 = pm[2] || 0, p2s25 = pm[3] || 0, pBulge = pm[4] || 0, pSub18 = pm[5] || 0;
  const flg = (c.flags && c.flags !== 'NONE') ? (' (' + esc(c.flags) + ')') : '';
  const pmAll = (c.pm1_all != null) ? (c.pm1_all + ' unrestricted sense pre-mRNA 1-mm gene(s)') : '';
  const svgToks = [], bdgToks = [], tipParts = [];
  if(p0 > 0){ svgToks.push('intron 0-mm'); bdgToks.push('Intron 0-mm (' + p0 + ')'); tipParts.push(p0 + ' deep-intronic sense pre-mRNA 0-mm match(es)' + flg); }
  if(pSub18 > 0){ svgToks.push(svgToks.length ? '18-mer' : '18-nt core'); bdgToks.push('18-nt Core (' + pSub18 + ')'); tipParts.push(pSub18 + ' non-constrained 18-nt sub-core match(es)' + (p0 === 0 && s1 === 0 && p1s50 === 0 ? flg : '')); }
  if(s1 > 0 || p1s50 > 0){ svgToks.push('1-mm'); bdgToks.push('1-mm'); tipParts.push((s1 ? (s1 + ' spliced 1-mm') : '') + (s1 && p1s50 ? ' + ' : '') + (p1s50 ? (p1s50 + ' <=50bp-SS 1-mm') : '') + (p0 === 0 ? flg : '')); }
  if(pBulge > 0){ svgToks.push('bulge'); bdgToks.push('1-nt Bulge (' + pBulge + ')'); tipParts.push(pBulge + ' non-constrained 1-nt bulge hit(s)'); }
  if(sWob > 0 || pWob50 > 0){ svgToks.push('wobble'); bdgToks.push('Wobble'); tipParts.push((sWob ? (sWob + ' spliced G:U wobble') : '') + (sWob && pWob50 ? ' + ' : '') + (pWob50 ? (pWob50 + ' <=50bp-SS wobble') : '')); }
  if(p2s25 > 0){ svgToks.push(svgToks.length ? '2-mm' : '25bp 2-mm'); bdgToks.push('25bp 2-mm (' + p2s25 + ')'); tipParts.push(p2s25 + ' non-constrained <=25bp-SS 2-mm hit(s)'); }
  const hasLncSub18 = Boolean(c.flags && /lncRNA/i.test(c.flags) && /sub18/i.test(c.flags));
  if(hasLncSub18 && svgToks.length === 0){
    svgToks.push('lncRNA 18-mer');
    bdgToks.push('lncRNA 18-mer');
    tipParts.push('1 deep-intronic non-coding lncRNA 18-nt sub-core match' + flg + ' (0 protein-coding <=1-mm/wobble/25bp-SS/18-mer hits)');
  }
  const visToks = svgToks.slice(0, 2);
  const moreEllip = svgToks.length > 2 ? '\\u2026' : '';
  let shortBody = visToks.join(' + ') + moreEllip;
  if(shortBody.length > 18) shortBody = visToks.map(t => t.replace('intron 0-mm','intron 0mm').replace('2-mm','2mm').replace('1-mm','1mm')).join('+') + moreEllip;
  const short = shortBody ? ('Caution (' + shortBody + ')') : 'Caution (non-CNS hit)';
  const bdgExtra = bdgToks.length > 2 ? (' +' + (bdgToks.length - 2)) : '';
  const badge = bdgToks.length ? ('Caution &middot; ' + bdgToks.slice(0, 2).join(' + ') + bdgExtra) : 'Caution &middot; Non-CNS Hit';
  const tip = (tipParts.length ? tipParts.join('; ') : 'Non-constrained reference match') + ' (zero constrained CNS pLI >= 0.9 hits' + (pmAll ? '; ' + pmAll : '') + '); empirical microwalk required';
  return {short, badge, tip};
}
function statusBadge(st, c=null){
  const s = String(st || '');
  if(s==='PASS_CLEAN_GE2MM') return '<span class="px-1.5 py-0.5 rounded font-mono font-semibold text-[var(--success)] border border-[var(--success)] text-xs whitespace-nowrap" title="Zero 0-mm, 1-mm, wobble, 2-mm (<=25bp), bulge, or 18-nt sub-core off-target hits">Pass &middot; Clean (&ge;2mm)</span>';
  if(s.startsWith('CAUTION')){
    const cs = cautionSummary(c);
    return `<span class="px-1.5 py-0.5 rounded font-mono text-[var(--warning)] border border-[var(--warning)] text-xs whitespace-nowrap" title="${cs.tip}">${cs.badge}</span>`;
  }
  if(s.startsWith('WARN')) return '<span class="px-1.5 py-0.5 rounded font-mono font-semibold text-[var(--error)] border border-[var(--error)] text-xs whitespace-nowrap" title="1-mm, wobble, 1-nt bulge, or RNase H1 2-mm gapmer hit on a LoF-intolerant (pLI >= 0.9) CNS gene">Warn &middot; CNS Hit</span>';
  if(s.startsWith('FAIL')) return '<span class="px-1.5 py-0.5 rounded font-mono font-bold text-[var(--error)] border border-[var(--error)] text-xs whitespace-nowrap" title="Exact 0-mismatch full-length or protein-coding 18-nt sub-core off-target hit across GENCODE v46">Fail &middot; 0-mm</span>';
  return '<span class="text-[var(--muted-foreground)] font-mono text-xs">None</span>';
}

function renderLocusSsoSvg(candId, sig){
  const isBadCis = x => x.st.startsWith('FAIL') || x.st.startsWith('WARN');
  const cis = DATA_CIS.filter(c => c.sc === candId || c.pid === candId).sort((a,b)=>(b.lead-a.lead)||(Number(isBadCis(a))-Number(isBadCis(b)))||(a.rk-b.rk));
  const L = 14, R = 446, W = R - L;
  const mapTop = p => L + ((p - sig.win_lo) / Math.max(1, sig.win_hi - sig.win_lo)) * W;
  const mapBot = p => L + ((p - sig.zoom_lo) / Math.max(1, sig.zoom_hi - sig.zoom_lo)) * W;
  const dirTxt = sig.strand === '+' ? "5' \u2192 3' (+ strand)" : "3' \u2190 5' (- strand)";
  let exSvg = '', snpSvg = '', zoomBandSvg = '', zoomExSvg = '', zoomSnpLineSvg = '', zoomSnpDotSvg = '', ssoSvg = '';
  sig.exons.forEach((ex, idx) => {
    const x1 = Math.max(L, mapTop(ex.lo)), x2 = Math.min(R, mapTop(ex.hi)), xm = (x1 + x2) / 2;
    const col = ex.kind==='ce' ? 'var(--error)' : (ex.kind==='skip' ? 'var(--warning)' : 'var(--primary)');
    const dash = ex.kind==='ce' ? 'stroke-dasharray="3,2"' : '';
    const ly = idx === 1 ? 54 : 34;
    const anchor = idx === 0 ? 'start' : (idx === 2 ? 'end' : (xm < 130 ? 'start' : (xm > 330 ? 'end' : 'middle')));
    const tx = anchor==='start' ? (idx===0 ? (x1 > L + 36 ? Math.max(L, x1 - 6) : L) : Math.max(L, x1)) : (anchor==='end' ? Math.min(R, idx===2 ? R : x2) : xm);
    const parts = Array.isArray(ex.parts) && ex.parts.length ? ex.parts : [[ex.lo, ex.hi]];
    const rectsHtml = parts.map(([plo, phi]) => {
      const px1 = Math.max(L, mapTop(plo)), px2 = Math.min(R, mapTop(phi));
      return `<rect x="${px1.toFixed(1)}" y="61" width="${Math.max(6, px2-px1).toFixed(1)}" height="16" rx="3" fill="${col}" stroke="var(--foreground)" stroke-opacity="0.25" ${dash}/>`;
    }).join('');
    exSvg += `${rectsHtml}
      <text x="${tx.toFixed(1)}" y="${ly}" text-anchor="${anchor}" font-size="12.4" font-weight="600" fill="${idx===1?col:'var(--foreground)'}">${esc(ex.lbl)}</text>`;
  });
  const snpItems = (sig.snps||[]).map(sn => ({...sn, sx: Math.max(L+14, Math.min(R-14, mapTop(sn.pos)))})).sort((a,b)=>a.sx-b.sx);
  const spanItems = sig.spans || [];
  const bothTop = snpItems.length > 0 && spanItems.length > 0;
  let maxSnpY = 86;
  const rowRightBySlot = [-999, -999, -999];
  snpItems.forEach((sn) => {
    const sx = sn.sx;
    const estW = Math.max(84, sn.lbl.length * 7.6);
    const sAnchor = sx < 155 ? 'start' : (sx > 305 ? 'end' : 'middle');
    const tx = sAnchor === 'start' ? Math.max(L, sx - 6) : (sAnchor === 'end' ? Math.min(R, sx + 6) : sx);
    const estL = sAnchor === 'start' ? tx : (sAnchor === 'end' ? tx - estW : tx - estW / 2);
    const estR = estL + estW;
    let slot = 0;
    while(slot < 2 && estL < rowRightBySlot[slot] + 10) slot++;
    rowRightBySlot[slot] = Math.max(rowRightBySlot[slot], estR);
    const tickEnd = 88;
    const dotY = 90;
    const ty = 105 + slot * 17;
    if(ty > maxSnpY) maxSnpY = ty;
    const bgX = Math.max(L - 2, estL - 3), bgW = Math.min(W + 4, estW + 6);
    snpSvg += `<line x1="${sx.toFixed(1)}" y1="69" x2="${sx.toFixed(1)}" y2="${tickEnd}" stroke="var(--warning)" stroke-width="1.5"/>
      <circle cx="${sx.toFixed(1)}" cy="${dotY}" r="3.2" fill="var(--warning)"/>
      <rect x="${bgX.toFixed(1)}" y="${ty-11}" width="${bgW.toFixed(1)}" height="14" rx="2" fill="var(--card)" fill-opacity="0.88"/>
      <text x="${tx.toFixed(1)}" y="${ty}" text-anchor="${sAnchor}" font-size="12.2" font-family="monospace" fill="var(--muted-foreground)">${esc(sn.lbl)}</text>`;
  });
  spanItems.forEach((sp, spIdx) => {
    const sx1 = Math.max(L+6, mapTop(sp.lo)), sx2 = Math.min(R-6, mapTop(sp.hi)), sm = (sx1 + sx2)/2;
    const sAnchor = sm < 130 ? 'start' : (sm > 330 ? 'end' : 'middle');
    const spY = (bothTop ? maxSnpY + 14 : 86) + spIdx * 28;
    const spTxtY = spY + 16;
    if(spTxtY > maxSnpY) maxSnpY = spTxtY;
    snpSvg += `<line x1="${sx1.toFixed(1)}" y1="${spY}" x2="${sx2.toFixed(1)}" y2="${spY}" stroke="var(--warning)" stroke-width="2"/>
      <line x1="${sx1.toFixed(1)}" y1="${spY-5}" x2="${sx1.toFixed(1)}" y2="${spY+5}" stroke="var(--warning)" stroke-width="1.5"/>
      <line x1="${sx2.toFixed(1)}" y1="${spY-5}" x2="${sx2.toFixed(1)}" y2="${spY+5}" stroke="var(--warning)" stroke-width="1.5"/>
      <text x="${sm.toFixed(1)}" y="${spTxtY}" text-anchor="${sAnchor}" font-size="12.3" font-family="monospace" font-weight="600" fill="var(--warning)">${esc(sp.lbl)}</text>`;
  });
  const zoomLblY = Math.max(134, maxSnpY + 20);
  const zoomPolyY = zoomLblY + 8;
  const zoomAxisY = zoomPolyY + 22;
  const zt1 = Math.max(L, mapTop(sig.zoom_lo)), zt2 = Math.max(zt1 + 2, Math.min(R, mapTop(sig.zoom_hi)));
  const hasNotes = Boolean(sig.iv_notes);
  const rowH = hasNotes ? 68 : 48;
  const zSpans = sig.zoom_spans || [];
  const startRowY = zoomAxisY + 22;
  let baseRowY = startRowY;
  if(cis.length === 0 && zSpans.length === 0){
    const emptyNote = sig.empty_cis_note || ('Isoform locus: ' + sig.chrom + ':' + sig.zoom_lo + '-' + sig.zoom_hi);
    ssoSvg = `<rect x="${L+10}" y="${startRowY+2}" width="${W-20}" height="30" rx="4" fill="var(--background)" stroke="var(--warning)" stroke-width="1.4" stroke-dasharray="4,3"/>
      <text x="230" y="${startRowY+22}" text-anchor="middle" font-size="12.5" font-family="monospace" fill="var(--foreground)">${esc(emptyNote)}</text>`;
    baseRowY = startRowY + 42;
  } else {
    cis.forEach((c, idx) => {
      const y = startRowY + idx * rowH;
      const bx1 = Math.max(L, mapBot(Number(c.lo))), bx2 = Math.min(R, mapBot(Number(c.hi)));
      const isFail = c.st.startsWith('FAIL');
      const isWarn = c.st.startsWith('WARN');
      const bCol = c.st==='PASS_CLEAN_GE2MM' ? 'var(--success)' : ((isWarn || isFail) ? 'var(--error)' : 'var(--warning)');
      const cs = c.st.startsWith('CAUTION') ? cautionSummary(c) : null;
      const stShort = c.st==='PASS_CLEAN_GE2MM' ? 'Clean (\u22652mm)' : (isWarn ? 'Warn CNS Hit' : (isFail ? 'Fail 0-mm' : cs.short));
      const ivNote = (sig.iv_notes && sig.iv_notes[String(c.rk)]) ? sig.iv_notes[String(c.rk)] : '';
      const barStroke = isWarn ? 'stroke="var(--foreground)" stroke-dasharray="2,2"' : (isFail ? 'stroke="var(--foreground)" stroke-width="1"' : '');
      const noteCol = c.st==='PASS_CLEAN_GE2MM' ? 'var(--success)' : ((isFail || isWarn) ? 'var(--error)' : 'var(--warning)');
      const rawBw = Math.max(0, bx2 - bx1), drawBw = Math.max(5, rawBw);
      const drawBx = Math.max(L, Math.min(R - drawBw, (bx1 + bx2) / 2 - drawBw / 2));
      const ivLbl = (c.lead ? '★ ' : '') + '#' + c.rk + ' ' + String(c.iv || '');
      const ivW = Math.min(265, Math.ceil(ivLbl.length * 7.5 + 8));
      const stW = Math.ceil(stShort.length * 7.6 + 8);
      const metaLbl = `${c.len}bp \u00b7 Tm=${c.tm}\u00b0C \u00b7 max AVI=${c.avi}`;
      const metaW = Math.min(320, Math.ceil(metaLbl.length * 7.4 + 8));
      ssoSvg += `<g>${cs?`<title>${cs.tip}</title>`:''}
        <line x1="${L}" y1="${y+4.5}" x2="${R}" y2="${y+4.5}" stroke="var(--card-border)" stroke-width="1.5"/>
        <rect x="${drawBx.toFixed(1)}" y="${y}" width="${drawBw.toFixed(1)}" height="9" rx="3" fill="${bCol}" ${barStroke}/>
        <rect x="${L-2}" y="${y+12}" width="${ivW}" height="15" rx="3" fill="var(--card)" fill-opacity="0.94"/>
        <rect x="${(R - stW + 2).toFixed(1)}" y="${y+12}" width="${stW}" height="15" rx="3" fill="var(--card)" fill-opacity="0.95"/>
        <rect x="${L-2}" y="${y+29}" width="${metaW}" height="14" rx="3" fill="var(--card)" fill-opacity="0.92"/>
        <text x="${L}" y="${y+24}" font-size="12.5" font-family="monospace" font-weight="${c.lead?'700':'500'}" fill="var(--foreground)">${c.lead?'★ ':''}#${c.rk} ${esc(c.iv)}</text>
        <text x="${R}" y="${y+24}" text-anchor="end" font-size="12.4" font-family="monospace" font-weight="600" fill="${bCol}">${esc(stShort)}</text>
        <text x="${L}" y="${y+40}" font-size="12.3" font-family="monospace" fill="var(--muted-foreground)">${metaLbl}</text>
        ${ivNote?`<rect x="${L-2}" y="${y+45}" width="${Math.min(W+4, Math.ceil((ivNote.length+2)*6.8+8))}" height="14" rx="3" fill="var(--card)" fill-opacity="0.92"/><text x="${L}" y="${y+56}" font-size="12.2" fill="${noteCol}">&#9656; ${esc(ivNote)}</text>`:''}
      </g>`;
    });
    baseRowY = startRowY + cis.length * rowH;
    zSpans.forEach((zs, zIdx) => {
      const zy = baseRowY + zIdx * 54;
      const zx1 = Math.max(L, mapBot(Number(zs.lo))), zx2 = Math.min(R, mapBot(Number(zs.hi)));
      const zCol = zs.tone==='clean' ? 'var(--success)' : (zs.tone==='hazard' ? 'var(--error)' : 'var(--warning)');
      const rawZw = Math.max(0, zx2 - zx1), drawZw = Math.max(5, rawZw);
      const drawZx = Math.max(L, Math.min(R - drawZw, (zx1 + zx2) / 2 - drawZw / 2));
      const zLblW = Math.min(W + 4, Math.ceil(String(zs.lbl || '').length * 7.2 + 8));
      const zSubW = Math.min(W + 4, Math.ceil(String(zs.sub || '').length * 7.3 + 8));
      ssoSvg += `<g>
        <line x1="${L}" y1="${zy+4.5}" x2="${R}" y2="${zy+4.5}" stroke="var(--card-border)" stroke-width="1.5"/>
        <rect x="${drawZx.toFixed(1)}" y="${zy}" width="${drawZw.toFixed(1)}" height="9" rx="2.5" fill="${zCol}" fill-opacity="0.78" stroke="${zCol}" stroke-dasharray="3,2"/>
        <rect x="${L-2}" y="${zy+12}" width="${zLblW}" height="15" rx="3" fill="var(--card)" fill-opacity="0.94"/>
        ${zs.sub ? `<rect x="${L-2}" y="${zy+29}" width="${zSubW}" height="14" rx="3" fill="var(--card)" fill-opacity="0.92"/>` : ''}
        <text x="${L}" y="${zy+24}" font-size="12.4" font-weight="600" fill="${zCol}">${esc(zs.lbl)}</text>
        <text x="${L}" y="${zy+40}" font-size="12.2" font-family="monospace" fill="var(--muted-foreground)">${esc(zs.sub || '')}</text>
      </g>`;
    });
    baseRowY += zSpans.length * 54;
  }
  const bandBotY = Math.max(zoomAxisY + 12, baseRowY - 6);
  sig.exons.forEach((ex) => {
    const col = ex.kind==='ce' ? 'var(--error)' : (ex.kind==='skip' ? 'var(--warning)' : 'var(--primary)');
    if(ex.hi >= sig.zoom_lo && ex.lo <= sig.zoom_hi){
      const zx1 = Math.max(L, mapBot(Math.max(ex.lo, sig.zoom_lo))), zx2 = Math.min(R, mapBot(Math.min(ex.hi, sig.zoom_hi)));
      const zw = Math.max(5, zx2 - zx1), zmid = zx1 + zw / 2;
      const shortEx = String(ex.lbl || '').split('(')[0].trim();
      const exAnchor = zmid < 120 ? 'start' : (zmid > 340 ? 'end' : 'middle');
      const exTx = exAnchor === 'start' ? zx1 : (exAnchor === 'end' ? zx2 : zmid);
      zoomBandSvg += `<rect x="${zx1.toFixed(1)}" y="${zoomAxisY}" width="${zw.toFixed(1)}" height="${(bandBotY - zoomAxisY).toFixed(1)}" fill="${col}" fill-opacity="0.06"/>
        <line x1="${zx1.toFixed(1)}" y1="${zoomAxisY}" x2="${zx1.toFixed(1)}" y2="${bandBotY}" stroke="${col}" stroke-opacity="0.25" stroke-dasharray="2,2"/>
        <line x1="${zx2.toFixed(1)}" y1="${zoomAxisY}" x2="${zx2.toFixed(1)}" y2="${bandBotY}" stroke="${col}" stroke-opacity="0.25" stroke-dasharray="2,2"/>`;
      zoomExSvg += `<rect x="${zx1.toFixed(1)}" y="${zoomAxisY-6}" width="${zw.toFixed(1)}" height="12" rx="2" fill="${col}" fill-opacity="0.35" stroke="${col}" stroke-width="1.1"/>
        <text x="${exTx.toFixed(1)}" y="${zoomAxisY-10}" text-anchor="${exAnchor}" font-size="12.0" font-weight="600" fill="${col}">${esc(shortEx)}</text>`;
    }
  });
  snpItems.forEach((sn) => {
    if(sn.pos >= sig.zoom_lo && sn.pos <= sig.zoom_hi){
      const zsx = Math.max(L + 4, Math.min(R - 4, mapBot(sn.pos)));
      zoomSnpLineSvg += `<line x1="${zsx.toFixed(1)}" y1="${zoomAxisY-6}" x2="${zsx.toFixed(1)}" y2="${bandBotY}" stroke="var(--warning)" stroke-opacity="0.55" stroke-width="1.1" stroke-dasharray="2,2"/>`;
      zoomSnpDotSvg += `<circle cx="${zsx.toFixed(1)}" cy="${zoomAxisY}" r="3.0" fill="var(--warning)"/>`;
    }
  });
  const loLbl = sig.zoom_lo.toLocaleString(), hiLbl = sig.zoom_hi.toLocaleString();
  const loW = loLbl.length * 7.4 + 4, hiW = hiLbl.length * 7.4 + 4;
  const h = baseRowY + 12;
  return `<svg viewBox="0 0 460 ${h}" class="w-full h-auto block select-none" role="img" aria-label="GRCh38 locus and steric SSO coordinate map">
    <text x="${L}" y="15" font-size="12.5" font-family="monospace" fill="var(--muted-foreground)">${esc(sig.chrom)}:${sig.win_lo.toLocaleString()}-${sig.win_hi.toLocaleString()} \u00b7 ${esc(dirTxt)}</text>
    <polygon points="${zt1.toFixed(1)},69 ${zt2.toFixed(1)},69 ${R},${zoomPolyY} ${L},${zoomPolyY}" fill="var(--primary)" fill-opacity="0.06" stroke="var(--border)" stroke-dasharray="3,3"/>
    <line x1="${L}" y1="69" x2="${R}" y2="69" stroke="var(--border)" stroke-width="2.2"/>
    ${snpSvg}${exSvg}
    <text x="${L}" y="${zoomLblY}" font-size="12.4" font-family="monospace" fill="var(--primary)">Zoom: ${esc(sig.chrom)}:${loLbl}-${hiLbl} (1-based GRCh38)</text>
    ${zoomBandSvg}${zoomSnpLineSvg}
    <line x1="${L}" y1="${zoomAxisY}" x2="${R}" y2="${zoomAxisY}" stroke="var(--foreground)" stroke-opacity="0.35" stroke-width="1.5"/>
    <line x1="${L}" y1="${zoomAxisY-3}" x2="${L}" y2="${zoomAxisY+3}" stroke="var(--muted-foreground)" stroke-width="1.2"/>
    <line x1="${R}" y1="${zoomAxisY-3}" x2="${R}" y2="${zoomAxisY+3}" stroke="var(--muted-foreground)" stroke-width="1.2"/>
    <rect x="${L-2}" y="${zoomAxisY+6}" width="${loW.toFixed(1)}" height="11" rx="2" fill="var(--card)" fill-opacity="0.88"/>
    <rect x="${(R-hiW+2).toFixed(1)}" y="${zoomAxisY+6}" width="${hiW.toFixed(1)}" height="11" rx="2" fill="var(--card)" fill-opacity="0.88"/>
    <text x="${L}" y="${zoomAxisY+15}" font-size="12.0" font-family="monospace" fill="var(--muted-foreground)">${loLbl}</text>
    <text x="${R}" y="${zoomAxisY+15}" text-anchor="end" font-size="12.0" font-family="monospace" fill="var(--muted-foreground)">${hiLbl}</text>
    ${zoomExSvg}${zoomSnpDotSvg}${ssoSvg}
  </svg>`;
}
"""


def build_dossier_js_svg_core(extra_pdb_ids: Iterable[str] = ()) -> str:
    """Build DOSSIER_JS_SVG_CORE with the union of BASELINE_BARE_PDB_IDS and dynamically discovered active PDB IDs."""
    merged: list[str] = list(BASELINE_BARE_PDB_IDS)
    seen = set(merged)
    for raw_pid in sorted({str(x).strip().upper() for x in extra_pdb_ids if str(x).strip()}):
        if _PDB_ID_VALID_RE.match(raw_pid) and raw_pid not in seen:
            merged.append(raw_pid)
            seen.add(raw_pid)
    return _DOSSIER_JS_SVG_CORE_TEMPLATE.replace("__BARE_PDB_ALT__", "|".join(merged))


DOSSIER_JS_SVG_CORE = build_dossier_js_svg_core()
