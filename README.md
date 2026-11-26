# Pashto OCR Reliability Prediction and Human-Review Triage

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![OCR](https://img.shields.io/badge/OCR-Tesseract-blue)
![ML](https://img.shields.io/badge/Machine%20Learning-Planned-green)
![Language](https://img.shields.io/badge/Language-Pashto-lightgrey)

> **Project status:** Research and implementation in progress. This README documents the proposed methodology, not completed experiments or measured results.

## Overview

Digitizing Pashto documents using optical character recognition (OCR) can make valuable textual resources more accessible for research, natural language processing, and digital preservation. However, OCR errors can reduce the usefulness of the resulting text, especially in low-resource languages.

This project aims to build a machine learning-based reliability prediction and human-review triage system for Pashto OCR outputs. Instead of developing a new OCR engine, it focuses on estimating the quality of existing OCR outputs and identifying documents that require human intervention.

The project is being developed as part of the MSc Artificial Intelligence program at Konya Technical University, Türkiye.

## Research Problem

Manually reviewing every OCR output is costly and time-consuming. OCR engine confidence scores provide useful information but may not accurately reflect actual transcription errors across different fonts, document types, and image conditions.

**Research question:** Can a supervised machine learning model predict Pashto OCR reliability more effectively than a simple confidence-based baseline, while reducing unnecessary manual review?

## Objectives

- Build a reproducible data preparation and OCR evaluation pipeline.
- Measure OCR errors against reference transcriptions.
- Investigate image-quality and OCR-derived features associated with recognition errors.
- Compare a machine learning approach with simple reliability baselines.
- Identify unreliable OCR outputs while minimizing manual review workload.
- Evaluate generalization to real-world document photographs.

## Proposed System Architecture

```mermaid
flowchart TD
    A[Pashto document images] --> B[Tesseract OCR]
    A --> C[Image feature extraction]
    B --> D[OCR text and confidence features]
    C --> E[Reliability prediction model]
    D --> E
    E --> F{Triage policy}
    F --> G[Accept]
    F --> H[Human review]
    F --> I[Reprocess]
    J[Reference transcriptions] --> K[Calculate CER and WER]
    B --> K
    K --> L[Training labels and evaluation]
    L -. Training only .-> E
```

Reference transcriptions are required for training and evaluation, but should not be required when predicting reliability on new, unlabeled documents.

## Planned Data Sources

| Source | Intended role | Considerations |
| --- | --- | --- |
| Zerak AI Pashto OCR dataset | Development and training | Clean-background samples may not reflect real-world image degradation. |
| KITAB sentence-level scanned text | Development and evaluation, subject to suitable Pashto samples and reference text | Verify language, transcription alignment, source identifiers and usage rights. |
| Real-world Pashto document photographs | Independent external evaluation | Planned collection covering variations in lighting, blur, fonts and capture conditions. |

Dataset availability, licensing, sample counts and annotation quality will be documented during implementation. The initial scope is Pashto only.

## Proposed Methodology

### 1. Data preparation and OCR

- Inspect images and reference transcriptions; remove invalid or duplicate records.
- Define a consistent Unicode and text normalization policy for Pashto.
- Run Tesseract OCR with Pashto language data (`pus`).
- Record recognized text, confidence information and source document identifiers.
- Preserve source grouping and document provenance throughout the pipeline.

### 2. Ground-truth error measurement

Character Error Rate (CER) and Word Error Rate (WER) measure the edit distance between OCR output and reference text at character and word level, respectively.

**CER = (substitutions + deletions + insertions) / reference character count**

**WER = (substitutions + deletions + insertions) / reference word count**

The primary proposed target is whether OCR output has a CER greater than 10%. Continuous CER prediction may also be investigated. Empty references and normalization rules will be handled explicitly. Sentence-level samples and page-level samples will be distinguished rather than treated as equivalent without validation.

### 3. Candidate features

| Feature group | Candidate features |
| --- | --- |
| OCR confidence | Mean, median, variability and proportion of low-confidence tokens |
| Image quality | Blur, contrast, brightness and resolution |
| Text statistics | Recognized text length, token counts and character-pattern statistics |

These are proposed features; their usefulness will be established experimentally. Ground-truth CER and WER are labels/evaluation metrics, not inference-time input features.

### 4. Baselines and proposed model

| Approach | Purpose |
| --- | --- |
| Tesseract confidence threshold | Simple baseline for identifying unreliable outputs |
| Mean training CER predictor | Reference baseline for continuous error prediction |
| Random Forest | Proposed supervised model for reliability prediction |

Thresholds and model settings will be selected using development data, not the final test set. The final triage policy may incorporate image quality and predicted reliability to distinguish review from reprocessing.

### 5. Data splitting and validation

- Use grouped splits by book or source document wherever identifiers are available.
- Prevent related pages or sentences from appearing across training and test sets.
- Use grouped cross-validation for model selection where feasible.
- Fit preprocessing steps and baselines using training data only.
- Reserve real-world photographs for external testing.

## Human-Review Triage

| Decision | Intended action |
| --- | --- |
| Accept | Retain OCR output predicted to be sufficiently reliable. |
| Review | Route uncertain or unreliable text to a human reviewer. |
| Reprocess | Flag documents that may benefit from improved image quality or another OCR attempt. |

The exact decision thresholds and reprocessing rules are to be validated during development.

## Evaluation and Success Criteria

| Metric | Proposed target |
| --- | --- |
| Recall for unreliable pages (CER > 10%) | At least 95% |
| Manual review workload reduction | At least 40% relative to reviewing every page |

Recall will be measured as the proportion of genuinely unreliable pages flagged for intervention. Workload reduction will be reported separately for human review and reprocessing, with unresolved reprocessing cases counted appropriately rather than assumed reliable. Additional metrics may include precision, F1-score, confusion matrices and mean absolute error for continuous CER prediction.

These are research targets, **not achieved results**. Results, including failures to meet targets, will be reported after experimentation.

## Planned Technology Stack

- **Python:** data processing and experimentation
- **Tesseract 5:** OCR baseline with Pashto language data
- **Pandas and NumPy:** dataset preparation and feature analysis
- **Scikit-learn:** proposed supervised modeling and evaluation
- **Matplotlib and Seaborn:** exploratory analysis and visualization
- **Jupyter Notebook:** reproducible experiments

## Proposed Repository Structure

```text
Pashto-OCR-Reliability-Prediction/
├── data/           # Dataset documentation and permitted sample data
├── notebooks/      # Exploratory analysis and experiments
├── src/            # OCR, feature extraction, training and evaluation code
├── results/        # Metrics, figures and experimental outputs
├── docs/           # Research notes and methodology
├── requirements.txt
└── README.md
```

This is a planned layout. Directories and dependency files will be added as implementation progresses. Installation and execution instructions will be provided once the pipeline is runnable.

## Development Roadmap

- [x] Define research problem, scope and proposed evaluation targets.
- [ ] Verify dataset sources, permissions and reference transcriptions.
- [ ] Implement OCR and text normalization pipeline.
- [ ] Calculate CER/WER and explore data quality.
- [ ] Extract candidate features and establish baselines.
- [ ] Train and validate reliability prediction models.
- [ ] Implement and evaluate triage policy.
- [ ] Collect and evaluate an independent real-world test set.
- [ ] Publish experimental results and reproducibility instructions.

## Limitations and Risks

- Limited representative Pashto OCR training data.
- Domain shift between clean scans and real-world photographs.
- Variations in Pashto typography, orthography and Unicode representation.
- Potential data leakage between samples from the same book or document.
- OCR confidence may be poorly calibrated across document types.
- Reliability predictions may not generalize to new OCR engines without further validation.

The underlying OCR engine may be replaced or compared in future work; the main research contribution is reliability prediction and review triage, not OCR text generation itself.

## Related Work and Resources

- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)
- [Official Tesseract language data](https://github.com/tesseract-ocr/tessdata)
- [Scikit-learn documentation](https://scikit-learn.org/)
- [Multilingual Wikipedia Analysis — related portfolio project](https://github.com/hodmanmusa/wikipedia-multilingual-analysis)

## Author

**Hazrat Musa Hodman**  
MSc Artificial Intelligence student, Konya Technical University  
Research interests: low-resource NLP, Pashto language technologies, applied machine learning and data engineering.

[GitHub](https://github.com/hodmanmusa) · [LinkedIn](https://www.linkedin.com/in/musa-hodman/)

## License and Data Usage

A code license will be selected and documented before release. Third-party datasets remain subject to their respective licenses and usage restrictions; no redistribution permission is implied by this repository.
