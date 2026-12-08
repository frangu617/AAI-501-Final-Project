# Predicting E-commerce Purchases

AAI-501 Final Team Project | University of San Diego | December 2026

Jagan Bakkiyanathan, Francisco Gutierrez, and Shahbaj Singh

This project explores how online shopping behavior relates to purchases using the UCI Online Shoppers Purchasing Intention dataset. After removing duplicate records, the analysis includes 12,205 sessions with 17 predictors and a binary purchase outcome.

Logistic regression and random forest were compared using all predictors, predictors excluding `PageValues`, and a predefined five-feature subset. Training used three-fold cross-validation with preprocessing fitted within each fold; 20% of sessions were reserved for final testing. K-Means separately grouped training sessions by browsing behavior.

The full random forest achieved the strongest test average precision (0.746) and an F1 score of 0.636, compared with 0.663 and 0.623 for logistic regression. Removing `PageValues` reduced the forest's average precision to 0.374, showing substantial dependence on that feature. K-Means identified three behavioral segments with purchase rates of 26.8% for engaged sessions, 15.2% for typical sessions, and 0.5% for bounce sessions.

These findings support retrospective analysis of purchase behavior. Deployment would require checking when features become available and validating performance on future data. The observed relationships do not establish causation, and the clusters were evaluated only on training sessions.

- **Final report:** [PDF](reports/final_report.pdf) | [Word](reports/final_report.docx)
- **Presentation:** [PowerPoint](reports/project_presentation.pptx) | [Slide overview](reports/presentation_preview.jpg)
- **Implementation:** [Source code](src/) | [Notebooks](notebooks/) | [Results](reports/)
- **Setup and reproduction:** [Environment guide](ENVIRONMENT.md); experiment and report commands are included in the final report.
- **Assignment requirements:** [Preserved original README](ASSIGNMENT_REQUIREMENTS.md)

AI assistance from OpenAI Codex and Anthropic Claude is documented in the final report.
