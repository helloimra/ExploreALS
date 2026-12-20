"""Canonical direct HTTPS single-file and multi-file open/publisher recipes for ExploreALS."""
from __future__ import annotations

SPRINGER_BROWN = "https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41586-022-04436-3/MediaObjects"
SPRINGER_MA = "https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41586-022-04424-7/MediaObjects"
SPRINGER_KLIM = "https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41593-018-0300-4/MediaObjects"
SPRINGER_MELAMED = "https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41593-018-0293-z/MediaObjects"

DIRECT_SINGLE_FILE_HTTPS: dict[str, str] = {
    "DS045_TRAUT": "https://static-content.springer.com/esm/art%3A10.1186%2Fs13024-025-00838-9/MediaObjects/13024_2025_838_MOESM1_ESM.xlsx",
    "DS031_ZHANG": "https://static-content.springer.com/esm/art%3A10.1038%2Fs41593-026-02300-5/MediaObjects/41593_2026_2300_MOESM8_ESM.xlsx",
    "DS_ZENG_APA": "https://static-content.springer.com/esm/art%3A10.1038%2Fs41593-025-02049-3/MediaObjects/41593_2025_2049_MOESM3_ESM.xlsx",
    "DS_BRYCE_APA": "https://static-content.springer.com/esm/art%3A10.1038%2Fs41593-025-02050-w/MediaObjects/41593_2025_2050_MOESM3_ESM.xlsx",
    "DS005_BYE": "https://static-content.springer.com/esm/art%3A10.1038%2Fs41593-025-02118-7/MediaObjects/41593_2025_2118_MOESM3_ESM.xlsx",
    "DS045_XML": "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12082929/fullTextXML",
    "DS046_OH_XML": "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10215566/fullTextXML",
    "DS_GENCODE_V46_TX": "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/release_46/gencode.v46.transcripts.fa.gz",
    "DS_GENCODE_V46_GTF": "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/release_46/gencode.v46.basic.annotation.gtf.gz",
    "DS_GENCODE_V46_COMP_GTF": "https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/release_46/gencode.v46.annotation.gtf.gz",
    "DS_GNOMAD_V41_CONSTRAINT": "https://storage.googleapis.com/gcp-public-data--gnomad/release/4.1/constraint/gnomad.v4.1.constraint_metrics.tsv",
    "DS_PDB_7CR2": "https://files.rcsb.org/download/7CR2.cif",
    "DS_PDB_7DJT": "https://files.rcsb.org/download/7DJT.cif",
    "DS_PDB_7ANW": "https://files.rcsb.org/download/7ANW.cif",
    "DS_PDB_7NAL": "https://files.rcsb.org/download/7NAL.cif",
    "DS_PDB_9TZY": "https://files.rcsb.org/download/9TZY.cif",
    "DS_PDB_6VN8": "https://files.rcsb.org/download/6VN8.cif",
    "DS_PDB_7K2V": "https://files.rcsb.org/download/7K2V.cif",
    "DS_PDB_4KC3": "https://files.rcsb.org/download/4KC3.cif",
    "DS_PDB_2Z0D": "https://files.rcsb.org/download/2Z0D.cif",
    "DS_PDB_1XFD": "https://files.rcsb.org/download/1XFD.cif",
    "DS_PDB_3NMR": "https://files.rcsb.org/download/3NMR.cif",
    "DS_AF_Q8N6W0": "https://alphafold.ebi.ac.uk/files/AF-Q8N6W0-F1-model_v6.cif",
    "DS_AF_Q99615": "https://alphafold.ebi.ac.uk/files/AF-Q99615-F1-model_v6.cif",
    "DS_ZENODO_17467446": "https://zenodo.org/records/17467446/files/Loops_count_matrix.zip?download=1",
    "DS_ZENODO_22701437": "https://zenodo.org/records/22701437/files/bed.7z?download=1",
    "DS_PXD043641_KONIG": "https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-026-70243-3/MediaObjects/41467_2026_70243_MOESM3_ESM.xlsx",
    "DS_PMID41986690_ZHOU_SOMATIC": "https://static-content.springer.com/esm/art%3A10.1038%2Fs41588-026-02570-6/MediaObjects/41588_2026_2570_MOESM4_ESM.xlsx",
    "DS_GSE296716_SLAMSEQ": "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE296nnn/GSE296716/suppl/GSE296716_grandslam_exp1_grandR.geo_sample_names.tsv.gz",
    "DS_SHIBATA2026_SETD5_ESM": "https://static-content.springer.com/esm/art%3A10.1038%2Fs42003-026-11466-4/MediaObjects/42003_2026_11466_MOESM3_ESM.xlsx",
}

DIRECT_MULTI_FILE_HTTPS: dict[str, list[tuple[str, str]]] = {
    "DS_CRYPTIC": [
        *[(f"Brown2022_41586_2022_4436_MOESM{i}_ESM.xls", f"{SPRINGER_BROWN}/41586_2022_4436_MOESM{i}_ESM.xls") for i in range(4, 11)],
        *[(f"Brown2022_41586_2022_4436_MOESM{i}_ESM.csv", f"{SPRINGER_BROWN}/41586_2022_4436_MOESM{i}_ESM.csv") for i in (11, 12, 13)],
        ("Brown2022_41586_2022_4436_MOESM14_ESM.xlsx", f"{SPRINGER_BROWN}/41586_2022_4436_MOESM14_ESM.xlsx"),
        *[(f"source_data/Brown2022_41586_2022_4436_MOESM{i}_ESM.xlsx", f"{SPRINGER_BROWN}/41586_2022_4436_MOESM{i}_ESM.xlsx") for i in range(15, 19)],
        ("Klim2019_41593_2018_300_MOESM3_ESM.xlsx", f"{SPRINGER_KLIM}/41593_2018_300_MOESM3_ESM.xlsx"),
        ("Ma2022_41586_2022_4424_MOESM1_ESM.pdf", f"{SPRINGER_MA}/41586_2022_4424_MOESM1_ESM.pdf"),
        *[(f"Ma2022_41586_2022_4424_MOESM{i}_ESM.xlsx", f"{SPRINGER_MA}/41586_2022_4424_MOESM{i}_ESM.xlsx") for i in (5, 6, 7)],
        *[(f"source_data/Ma2022_41586_2022_4424_MOESM{i}_ESM.xlsx", f"{SPRINGER_MA}/41586_2022_4424_MOESM{i}_ESM.xlsx") for i in range(8, 19)],
        *[(f"Melamed2019_41593_2018_293_MOESM{i}_ESM.xlsx", f"{SPRINGER_MELAMED}/41593_2018_293_MOESM{i}_ESM.xlsx") for i in range(3, 8)],
    ],
    "DS_PDB": [
        (f"pdb_0000{pid.lower()}.cif", f"https://files.rcsb.org/download/{pid}.cif")
        for pid in ("3EGD", "3KYQ", "3V5Z", "6J74", "6VCD")
    ] + [
        (f"pdb_0000{pid.lower()}.cif.gz", f"https://files.rcsb.org/download/{pid}.cif.gz")
        for pid in ("3EGD", "3KYQ", "3V5Z", "6J74", "6VCD")
    ],
    "DS_PDB_CGAS_STING": [
        ("pdb_00006mjw.cif", "https://files.rcsb.org/download/6MJW.cif"),
        ("pdb_00006lrc.cif", "https://files.rcsb.org/download/6LRC.cif"),
        ("pdb_00006nt5.cif", "https://files.rcsb.org/download/6NT5.cif"),
        ("pdb_00004ksy.cif", "https://files.rcsb.org/download/4KSY.cif"),
        ("pdb_00006mxe.cif", "https://files.rcsb.org/download/6MXE.cif"),
    ],
    "DS_PDB_NADSYN1_CYFIP2": [
        ("pdb_00006ofb.cif", "https://files.rcsb.org/download/6OFB.cif"),
        ("pdb_00003p8c.cif", "https://files.rcsb.org/download/3P8C.cif"),
        ("AF-Q6IA69-F1-model_v6.cif", "https://alphafold.ebi.ac.uk/files/AF-Q6IA69-F1-model_v6.cif"),
        ("AF-Q96F07-F1-model_v6.cif", "https://alphafold.ebi.ac.uk/files/AF-Q96F07-F1-model_v6.cif"),
    ],
    "DS_PDB_CFAP410": [
        ("8AXR.cif", "https://files.rcsb.org/download/8AXR.cif"),
        ("AF-O43822-F1-model_v6.cif", "https://alphafold.ebi.ac.uk/files/AF-O43822-F1-model_v6.cif"),
    ],
    "DS_PDB_KCNQ2_22SA_22SB": [
        ("pdb_22sa.cif", "https://files.rcsb.org/download/22SA.cif"),
        ("pdb_22sb.cif", "https://files.rcsb.org/download/22SB.cif"),
        ("pdb_7cr0.cif", "https://files.rcsb.org/download/7CR0.cif"),
        ("pdb_7cr2.cif", "https://files.rcsb.org/download/7CR2.cif"),
    ],
    "DS_PDB_TBK1": [
        ("5EOA.cif", "https://files.rcsb.org/download/5EOA.cif"),
        ("6NT9.cif", "https://files.rcsb.org/download/6NT9.cif"),
        ("6RSU.cif", "https://files.rcsb.org/download/6RSU.cif"),
    ],
    "DS_PDB_KCNMA1": [
        ("9JO3.cif", "https://files.rcsb.org/download/9JO3.cif"),
    ],
    "DS_PDB_ACTL6B_BAF": [
        ("AF-O94805-F1-model_v6.cif", "https://alphafold.ebi.ac.uk/files/AF-O94805-F1-model_v6.cif"),
        ("9UXC.cif", "https://files.rcsb.org/download/9UXC.cif"),
    ],
    "DS_PDB_INSR_IRA": [
        ("8VJB.cif", "https://files.rcsb.org/download/8VJB.cif"),
    ],
    "DS_PDB_EAAT2_KCC2": [
        (f"{pid}.cif.gz", f"https://files.rcsb.org/download/{pid}.cif.gz")
        for pid in (
            "6M22", "6M23", "7D14", "7D8Z", "7D90", "7S1X",
            "7VR8", "7XR4", "7XR6", "8CTC", "8CV2", "8CV3",
            "9JVV", "9JVW", "9JVX", "9RNJ",
        )
    ],
    "DS_GSE315972_ISOSEQ": [
        ("GSE315972_NYGC_isoseq_extended_annotations.gtf.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE315nnn/GSE315972/suppl/GSE315972_NYGC_isoseq_extended_annotations.gtf.gz"),
        ("GSE315972_NYGC_isoseq_fullLengthCounts_transcript.txt.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE315nnn/GSE315972/suppl/GSE315972_NYGC_isoseq_fullLengthCounts_transcript.txt.gz"),
        ("GSE315972_NYGC_isoseq_uniqueCounts_transcript.txt.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE315nnn/GSE315972/suppl/GSE315972_NYGC_isoseq_uniqueCounts_transcript.txt.gz"),
        ("GSE315972_series_matrix.txt.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE315nnn/GSE315972/matrix/GSE315972_series_matrix.txt.gz"),
    ],
    "DS_GSE116622_CONLON": [
        ("GSE116622_DS_leafcutter.ratios_Conlon_et_al_2018.txt.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE116nnn/GSE116622/suppl/GSE116622_DS_leafcutter.ratios_Conlon_et_al_2018.txt.gz"),
        ("GSE116622_sig.junctions.padj01.sorted_by_max_deltapsi_Conlon_et_al_2018.txt.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE116nnn/GSE116622/suppl/GSE116622_sig.junctions.padj01.sorted_by_max_deltapsi_Conlon_et_al_2018.txt.gz"),
        ("GSE116622_series_matrix.txt.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE116nnn/GSE116622/matrix/GSE116622_series_matrix.txt.gz"),
    ],
    "DS_GSE190442_YADAV": [
        ("GSE190442_aggregated_counts_postqc.csv.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE190nnn/GSE190442/suppl/GSE190442_aggregated_counts_postqc.csv.gz"),
        ("GSE190442_aggregated_metadata_postqc.csv.gz", "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE190nnn/GSE190442/suppl/GSE190442_aggregated_metadata_postqc.csv.gz"),
    ],
    "DS_ZENODO_18931240_ZFHX3": [
        ("ZFHX3_Genotypes_Motif_Comp_MinE_ALS_Controls_2026-04-08.csv", "https://zenodo.org/records/18931240/files/ZFHX3_Genotypes_Motif_Comp_MinE_ALS_Controls_2026-04-08.csv?download=1"),
        ("ZFHX3_Genotypes_Motif_Comp_Australian_ALS_2026-03-09.csv", "https://zenodo.org/records/18931240/files/ZFHX3_Genotypes_Motif_Comp_Australian_ALS_2026-03-09.csv?download=1"),
    ],
}
