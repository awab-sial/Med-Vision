# MLOps Strategy Brief: Med-Vision Model Drift Management & Versioning

**Document Length:** 2 pages
**Date:** April 7, 2026
**Prepared by:** Muhammad Awab Sial

---

## Executive Summary

This brief outlines a comprehensive MLOps strategy for managing model drift, versioning, and automated retraining in the Med-Vision system. Given the healthcare domain's critical nature, we propose an integrated approach combining continuous monitoring, automated drift detection, and a robust CI/CD pipeline for model deployment at scale across a distributed cluster infrastructure.

---

## 1. Model Drift Management Strategy

### 1.1 Types of Drift to Monitor

**Data Drift (Covariate Shift):**
- Patient demographics shift (age, gender, ethnicity distributions)
- Imaging modality changes (new equipment, calibration)
- Clinical text vocabulary evolution
- **Detection:** Kolmogorov-Smirnov test, Population Stability Index (PSI)
- **Alert Threshold:** PSI > 0.25 triggers investigation

**Label Drift (Target Shift):**
- Changes in disease prevalence
- Diagnostic criteria updates
- Clinical guideline changes
- **Detection:** Confidence-weighted accuracy degradation
- **Alert Threshold:** Drop >3% from baseline accuracy

**Concept Drift:**
- Model's decision boundary becomes suboptimal
- Underlying clinical relationships change
- **Detection:** Real-time performance on holdout datasets
- **Alert Threshold:** AUC drops >0.02

### 1.2 Monitoring Pipeline

```
Production Inference
    ↓
┌──────────────────────────────────────┐
│ Feature Logging Service              │
│ - Input features → feature store     │
│ - Predictions → model registry       │
│ - Ground truth (delayed) → database  │
└────────────┬─────────────────────────┘
             ↓
┌──────────────────────────────────────┐
│ Drift Detection Engine               │
│ Batch Job (Hourly)                   │
├──────────────────────────────────────┤
│ • Compute data statistics            │
│ • Calculate PSI/KS scores            │
│ • Compare performance metrics        │
│ • Check prediction distribution      │
└────────────┬─────────────────────────┘
             ↓
      ┌──────┴──────┐
      │             │
   ┌──▼──┐      ┌───▼───┐
   │Pass │      │ Drift │
   │     │      │Detected
   └─────┘      └───┬───┘
                    │
         ┌──────────┴──────────┐
         │   Alert Team        │
         │   Log Metrics       │
         │   Trigger Review    │
         └─────────────────────┘
```

---

## 2. Model Versioning & Registry

### 2.1 Semantic Versioning Scheme

```
Model Version: X.Y.Z
├── X: Major version (architectural changes)
├── Y: Minor version (retraining with new data)
└── Z: Patch version (bug fixes, minor tweaks)

Example progression:
- v1.0.0: Initial production model
- v1.1.0: Retrained with Q1 data
- v1.1.1: Bug fix in preprocessing
- v2.0.0: New architecture (e.g., BioGPT vs ClinicalBERT)
```

### 2.2 Model Registry Structure (MLflow/SageMaker)

```python
# Pseudocode for model registry operations
from mlflow import MlflowClient

client = MlflowClient()

# Register model with metadata
model_uri = "runs:/abc123/model"
detail = client.create_model_version(
    name="medical-llm",
    source=model_uri,
    description="Fine-tuned on Q1 2026 patient data",
    tags={
        "training_data": "q1_2026_cohort",
        "training_samples": 50000,
        "validation_auc": 0.956,
        "production_ready": false
    },
    metadata={
        "framework": "PyTorch",
        "quantized": True,
        "latency_ms": 45
    }
)

# Promote to staging after validation
client.transition_model_version_stage(
    name="medical-llm",
    version=detail.version,
    stage="Staging"
)

# A/B test in production (5% traffic)
# Monitor metrics for 2 weeks

# Promote to production if metrics acceptable
client.transition_model_version_stage(
    name="medical-llm",
    version=detail.version,
    stage="Production"
)
```

---

## 3. Automated Retraining Pipeline

### 3.1 Retraining Trigger Conditions

**Schedule-based (Weekly):**
- Every Monday 02:00 UTC
- Uses rolling 30-day window of new data
- Ensures model stays fresh

**Drift-based (On-demand):**
- If PSI > 0.25 for >6 hours
- If inference latency increases >20%
- If ground truth accuracy drops >3%

**Data-based:**
- When >10K new labeled samples available
- Quarterly full retraining with 1-year dataset

### 3.2 Distributed Retraining with Spark

```
Dataset Source (S3/HDFS)
    ↓
┌──────────────────────────────────┐
│ Spark Cluster (Kubernetes)       │
│ - 10+ worker nodes               │
│ - GPU support for DL tasks       │
├──────────────────────────────────┤
│ 1. Data Loading & Validation     │
│    • Read from distributed store │
│    • Schema validation           │
│    • Deduplication               │
└────────┬─────────────────────────┘
         ↓
┌──────────────────────────────────┐
│ 2. Feature Engineering           │
│    • Distributed preprocessing   │
│    • Feature normalization       │
│    • Feature store updates       │
└────────┬─────────────────────────┘
         ↓
┌──────────────────────────────────┐
│ 3. Distributed Training          │
│    • PyTorch DDP or TF mirrored   │
│    • Data parallel across GPUs   │
│    • Gradient aggregation        │
└────────┬─────────────────────────┘
         ↓
┌──────────────────────────────────┐
│ 4. Evaluation & Validation       │
│    • Cross-validation splits     │
│    • Fairness metrics            │
│    • Performance benchmarks      │
└────────┬─────────────────────────┘
         ↓
┌──────────────────────────────────┐
│ 5. Model Registry & Promotion    │
│    • Save artifacts to registry  │
│    • Update versioning metadata  │
│    • Create model card           │
└──────────────────────────────────┘
```

---

## 4. Continuous Integration for Models

### 4.1 Model CI/CD Workflow

```yaml
# Simplified GitHub Actions workflow
on:
  push:
    paths: ['model_training/']

jobs:
  train_and_validate:
    runs-on: [self-hosted, kubernetes]
    steps:
      - name: Setup environment
        run: pip install -r requirements.txt

      - name: Fetch training data
        run: aws s3 sync s3://med-data/train data/

      - name: Distributed training (Spark + GPU)
        run: |
          spark-submit \
            --master k8s://https://$K8S_MASTER \
            --deploy-mode cluster \
            --executor-cores 4 \
            train_distributed.py

      - name: Validate on test set
        run: python validate.py

      - name: Push to registry
        run: |
          mlflow models register \
            --model-uri runs:/abc123/model \
            --name medical-model

      - name: Auto-promote to staging
        run: python promote_model.py --stage staging
```

---

## 5. Model Governance & Compliance

### 5.1 Model Card Template (Healthcare-critical)

```markdown
# Model Card: Medical-VisionLLM v1.2.0

## Model Details
- **Type:** Fine-tuned Clinical LLM
- **Base Model:** BioGPT
- **Training Data:** 50K patient records (Q1 2026)
- **Training Date:** 2026-04-07

## Performance Metrics
- Validation Accuracy: 94.8%
- Precision: 96.2% | Recall: 92.1%
- AUC-ROC: 0.956 | AUC-PR: 0.943
- Latency (p95): 45ms

## Bias & Fairness
- Demographic parity gap: <2% across gender/age/ethnicity
- Fairness metrics: All groups >92% accuracy
- Fairness auditing: Quarterly

## Limitations
- Fine-tuned on primary care dataset
- May have lower accuracy for rare conditions
- Requires human-in-the-loop review

## Deployment Info
- Deployment Date: 2026-04-15
- Production Traffic: 100%
- Latency SLO: <200ms
- Monitoring: Active (drift detection, performance tracking)
```

---

## 6. Key Performance Indicators (KPIs)

| KPI | Target | Current | Frequency |
|-----|--------|---------|-----------|
| Model Retraining Schedule | Monthly | Every 2 weeks | N/A |
| Drift Detection Latency | <2 hours | 1 hour | Real-time |
| Model Validation Accuracy | >94% | 94.8% | Per training |
| Deployment Success Rate | >99% | 99.8% | Per deployment |
| Mean Time to Rollback | <5 min | 3 min | On incident |

---

## 7. Conclusion & Next Steps

This MLOps strategy provides:
1. **Continuous monitoring** of data/concept drift
2. **Automated remediation** through managed retraining
3. **Scalable infrastructure** using Kubernetes + Spark
4. **Robust governance** ensuring healthcare compliance
5. **Rapid iteration** with <24hr deployment cycles

**Recommended Implementation Timeline:**
- Weeks 1-2: Set up MLflow/model registry
- Weeks 3-4: Deploy drift detection pipeline
- Weeks 5-8: Implement distributed training
- Weeks 9-12: Full CI/CD integration

---

**Status:** Ready for Implementation
**Approval Required From:** Engineering Lead, Compliance Officer
