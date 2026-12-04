# AAI-501 Final Team Project

For Python environment setup and notebook instructions, see [ENVIRONMENT.md](ENVIRONMENT.md).

## Introduction

The final team project in AAI 501 will give you an opportunity to identify an AI-driven problem, perform a hands-on project, and deliver a report and presentation as a team. To deliver a successful project, you should carefully read the final team project criteria and timelines. It is REQUIRED that you and your team use GitHub as a code hosting platform to manage version control and measure collaboration during this project. Creating and adding a [README](https://sandiego.instructure.com/courses/32490/files/4971097?wrap=1 "Instruction-README_GitHub-AAI (1\).docx") file to your GitHub repository is also necessary. You should follow and practice the [PEP 8](https://pep8.org/) – Style Guide for your Python code in the final project.

## Team Structure

Complete the final team project survey by Friday (Day 4) of the first week/module. Your instructor will assign you to a group with 2 or 3 members by the end of Week 1.

## Experiment Design

Define a problem using a dataset (publicly available or self-provided) and describe it in terms of its real-world organizational or business application. The complexity level of the problem should be at least comparable to one of your assignments. The problem should use at least two different types of AI and machine learning algorithms that we have studied in this course, such as Classification, Clustering, and Regression, in an investigation of the analytics solution to the problem. This investigation must include some aspects of experimental comparison. Depending on the problem, you may choose to experiment with different types of algorithms, e.g., different types of classifiers, and some experiments with tuning parameters of the algorithms. Alternatively, if your problem is suitable, you may use multiple algorithms (Clustering + Classification, etc.). Note that if there are a larger number of attributes in your selected dataset, you can try some type of feature selection to reduce the number of attributes. You may use summary statistics and visualization techniques to help you explain your findings in this project.

## Proposal

To ensure that you choose an appropriate project, turn in a 1-2 page proposal by the end of Module 3. Use this proposal document to demonstrate that you have completed some background work on your chosen topic. The proposal should begin with a clear and unambiguous statement of your topic and include all of the following:

1. A brief discussion of the problem and algorithms you intend to investigate, and the system you intend to build in doing so.
2. Identification of specific related course topics (e.g., heuristic search, classification, deep learning, NLP, CV, etc.).
3. Examples of expected behaviors of the system or the types of problems the algorithms you investigate are intended to handle.
4. The issues you expect to focus on.
5. A list of books/papers/articles or other resources you intend to use to inform your project efforts. This list forms the core of your project report reference list in APA 7.

Make sure that you will work very closely and constantly communicate with all of your teammates throughout the project to deliver multiple project deliverables every week.

## AI and Machine Learning Problems and Datasets

For this teamwork project, you may choose your own AI research problem and dataset. It can be a problem or a challenge from your workplace or one found in an online data source, such as [Kaggle](https://www.kaggle.com/datasets) or the [UCI Machine Learning Repository](http://archive.ics.uci.edu/ml). A list of potential project ideas is provided below for your reference, but feel free to choose any AI challenges not in this list that excites you the most:

- The application of AI techniques, such as machine learning and deep learning algorithms, to the healthcare and medical field has gained a lot of traction in the last few years. There are medical datasets, such as the Digital Database for Screening Mammography (DDSM), with a low signal-to-noise ratio that is available through open source projects, such as the [Cancer Imaging Archive Project](https://www.cancerimagingarchive.net/collection/cbis-ddsm/). Make informed decisions in determining which classification algorithms you learned from this class can be used to detect disease, and also offer some interpretation of your model's findings.
- Can we predict human activity from smartphone sensor data? Classify the readings from multiple sensors in a smartphone to identify activities like walking, walking upstairs, walking downstairs, sitting, standing, and lying. UCI has produced a [labeled dataset](http://archive.ics.uci.edu/ml/datasets/Human+Activity+Recognition+Using+Smartphones) related to this task.
- Understanding gender bias in book reviews using the techniques and data from [this project](https://md.ekstrandom.net/pubs/book-author-gender), along with [the code](https://github.com/BoiseState/bookdata-tools).
- Image classification is another alternative project. Use a pre-trained network or train your own (or some combination of both!) to classify images into specific categories. Some interesting datasets to use for this problem include the following:
  - The [notMNIST dataset](http://yaroslavvb.blogspot.com/2011/09/notmnist-dataset.html) expands on the classic MNIST dataset of handwritten digits: These are digits rendered in stylistic forms that you might see in logos as opposed to handwritten digits. The goal is to predict the digit from the image.
  - The [UCR Time Series](https://www.cs.ucr.edu/%7Eeamonn/time_series_data_2018/) archive contains several time series datasets extracted from scientific publications.
- You may also consider a more straightforward classification problem as a project, such as those from competition sites such as [Kaggle](https://www.kaggle.com/) or other open datasets. However, if you take this option, apply your creative spin on these projects rather than just "training a classifier." These projects are often unrealistically "clean" for a practical project. In particular, for structured datasets with 10 - 20 features, you will want to explain what the model learned, not just report accuracy. For example, explore variable importance to understand which features were most important in making good predictions. Then you may want to compare results with simpler models that use only these important features. If those simpler models work well, that is an interesting, actionable result—we can get adequate results by collecting just a few key features. Examples are:
  - Predict the loan status [fully paid, late, etc.] of a Lending Club loan, given the borrower's information.
  - Predict whether a transaction is fraudulent, given anonymized credit card transactions.
  - Use NYSE data and fundamental metrics to predict things like one-day-ahead prediction, the quality of momentum strategies, or security clustering strategies.
  - Use data on a breast cancer tumor to predict whether it is benign or malignant.
  - Build a network to predict who will die in the next season of Game of Thrones.

Some rules/tips about choosing AI challenges and data sets for your final projects:

1. Do not choose the problems that we have already analyzed in the course.
2. The dataset should not be small or made up. For this course, "small" is defined as fewer than 1000 examples in the dataset.
3. Choose a data set that does not require excessive data preprocessing. That said, some data preprocessing is expected.

## Groupwork Requirements

The final teamwork project is an essential component of our courses in the AAI program. This project is representative of the kind of collaborative project you may work on during your career and in real-world projects. A significant portion of your final grade is drawn from your participation in this final group project, so you are strongly encouraged to work within your team and ensure that each team member contributes equally to the final project deliverables. Team members should plan to have clear and ongoing communication with other members and engage with the project and its deliverables each week. Lack of participation and engagement with both your team and your final project can result in a failing grade for the course. While these are the expectations for the project work, if you do experience difficulty with project advancement or challenges with team dynamics, contact your instructor for assistance promptly. If you are unable to perform the project as a team, contact your instructor to explore pursuing the entire final project independently.

## Final Project Presentation

Prepare and record a final team project presentation by the end of Week 7. You may use any recording software you wish. Ensure that the sound quality of your video is good and that each member presents an equal portion of the presentation. The final project presentation is a chance to explain your problem and approach, provide your analysis results and interpretation, showcase what you have accomplished, and discuss your next step plan.

Upload your final team project presentation slides and group presentation, which should be between 20 and 30 minutes. Note that EVERY group member must participate in the final team project presentation. You might need to upload the recording to a video-sharing website, such as YouTube.com or Vimeo.com, and share the link to the recording on the title page of your presentation slides.

## Final Project Paper and Code

You must submit a well-written report on your final project and the complete, well-documented, and clean source code by the end of Week 7. Your report (without Appendices), including text and selected tables/graphs, should be approximately 10 pages in length and describe the AI algorithms you implemented or deployed together with the data on which they were tested. Furthermore, you should include a detailed analysis of results or system performance (depending on the project's scope). Write and submit your final project report in APA 7 style, similar to [(sample professional paper)](https://sandiego.instructure.com/courses/32490/files/4971093?wrap=1 "professional-annotated(1\)(1\).pdf").

The report, in Word or PDF, should contain the following contents:

- A description of the purpose, goals, and scope of your project. You should include references to papers you read on which your project and any algorithms you used are based. Include a discussion of whether you adapted a published algorithm or devised a new one, the range of problems and issues you addressed, and the relation of these problems and issues to the techniques and ideas covered in this course.
- A clear specification of the AI algorithms you used, with analysis, evaluation, and critique of the algorithm and your implementation. For algorithm comparison, it is preferred that empirical comparison results are presented graphically.
- An appendix that provides a list of each project participant and their detailed contributions to the project.

Your code should be clearly documented. Submit your code with the project report to Canvas (or GitHub link directly to a public repository in your report and Canvas). Remember that your project report serves as the tour guide for your readers to be able to repeat your project process and discover the same patterns as you did. Only one member of your team will need to submit the deliverables during this final project.

## Project Timeline

- Module 1 (by the end of week 1): The course instructor will group students into teams of two to three members. Canvas, USD Email, or Slack may be used to contact team members.
- Module 3 (by the end of week 3): One team representative will need to submit their 1-2 page project proposal.
- Module 7 (by the end of week 7): One team representative should submit deliverables for the course project in the final week:
  1. Final Project Presentation Slides (including the video link)
  2. Final Project Paper and Code (including the GitHub link)

It is critical to note that no extensions will be given for any of the final team projects due dates for any reason, and final team projects submitted after the final due date will not be graded. Note: Team members may not get the same grade on the Final Team Project, depending on each team member's level of contribution. In addition, you will submit the Peer Evaluation form individually using the separate assignment link in Module 7.

## Academic Integrity and AI Tool Use

Plagiarism includes presenting another person's code, work, or answers as your own, whether copied directly or paraphrased without proper citation. It can result in grade reductions, course failures, or expulsion. Consult the USD Code of Honor for further information.

Turnitin is enabled for submissions. Your instructor will receive a Similarity Report identifying passages that match external content. You are strongly encouraged to review your work without penalty using the Draft Coach extension in Google Docs before submitting it for final grading.

AI-assisted tools such as ChatGPT, Gemini, and GitHub Copilot should enhance your learning. If you use AI tools, you must **explicitly disclose, cite, and explain their contributions**, for example in code comments or report footnotes. Submitting AI-generated code or answers without sufficient understanding, modification, and justification is unacceptable. Proper attribution is required across all courses.

## Final Team Project Scoring Rubric

Assignment 7.2 is worth **280 points**. The rubric below preserves the criteria and rating levels provided in the assignment.

| Criterion | Weight | Maximum points | Meets or Exceeds Expectations | Approaches Expectations | Below Expectations |
| --- | --- | --- | --- | --- | --- |
| Project Selection and Setup, Including Image Set, Objectives, and Approach | 15% | 42 | **42:** Clearly stated objectives, feasible approach, available image set, and properly scoped project. | **31.5:** Project is defined but the approach lacks clarity and scoping is questionable, though feasible. | **21:** Poor-quality project description with questionable feasibility. |
| AI and Machine Learning Algorithm Descriptions, Theory and Source Code | 25% | 70 | **70:** Clear algorithm descriptions, explicit theory with proper mathematical/logical composition, and well-done, self-documenting source code. | **52.5:** Some deficiencies in algorithm descriptions, theory, or source code, but the project is successfully implemented. | **35:** Flaws in source code, theory, or accuracy cause erroneous results or prevent accomplishment of goals. |
| Execution and Output, Implementing Proper AI and Machine Learning Algorithms | 25% | 70 | **70:** Code executes on sample data and produces a complete dataset from multiple computer runs. | **52.5:** Some errors in code or result quality, but the project remains successful. | **35:** Project fails to produce expected results; credit depends on the portion that succeeded or was on the right track. |
| Analyzing the AI and Machine Learning Methods and Providing Results and Conclusions | 20% | 56 | **56:** Well-presented results, accurate conclusions, and a successful project. | **42:** Good results with some flaws or substandard presentation. | **28:** Results do not meet expectations; partial credit depends on conclusions drawn and partial success. |
| Report Format, Citations, Content | 15% | 42 | **42:** Report meets length requirements, is properly cited, and is professionally presented. | **31.5:** Some weaknesses in format, citations, or professionalism, but the overall project/results are effective. | **21:** Missing citations, report length more than 20% outside the required length, or unprofessional presentation. |

For every criterion, **Inadequate Attempt** means the submission does not meet graduate-level standards; **Non-Performance** earns zero points.

| Criterion | Inadequate Attempt | Non-Performance |
| --- | --- | --- |
| Project Selection and Setup | 10.5 | 0 |
| Algorithm Descriptions, Theory and Source Code | 17.5 | 0 |
| Execution and Output | 17.5 | 0 |
| Analysis, Results and Conclusions | 14 | 0 |
| Report Format, Citations, Content | 10.5 | 0 |

Review the Final Team Project Scoring Rubric in Module 7 and use Canvas's **Start Assignment** button to submit your assignment.


## Implemented model development and evaluation (December 3, 2026)

The repository requirements support the requested steps 2–6. The final report
must be approximately 10 pages excluding appendices, submitted in Word or PDF,
and include a detailed individual-contribution appendix. The presentation must
include every member and last 20–30 minutes. Slides must include the recording
link. GitHub collaboration and disclosure of AI assistance are required. This
verification uses the requirements recorded above; the current Canvas assignment
and any later instructor changes still need to be checked by the team.

Steps 2 and 3 are implemented in [src/run_experiments.py](src/run_experiments.py).
The existing preparation notebook is a separate exploratory workflow; experiments
load the original CSV and reproduce its cleaning and seeded split without relying
on notebook state or pretransformed exports.

```bash
source .venv/bin/activate
python -m pip install -r requirements-report.txt
python src/run_experiments.py
python src/run_clustering.py
python src/build_report.py
python -m unittest discover -s tests
ruff check src tests --select E,F --line-length 79
```

The experiment compares logistic regression and random forest using all 17
predictors, 16 predictors excluding `PageValues`, and a predefined five-feature
subset. Three-fold stratified training cross-validation tunes regularization,
class weights, and tree leaf size. All preprocessing is fitted inside folds.
Average precision selects candidates; thresholded metrics use a fixed 0.5.
The stratified 20% test set is used after model selection. The prior-probability
dummy is a reference rather than one of the two substantive algorithms.

| Held-out model | Average precision | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: |
| Logistic regression, full | 0.663 | 0.512 | 0.796 | 0.623 |
| Random forest, full | 0.746 | 0.755 | 0.550 | 0.636 |
| Logistic regression, no PageValues | 0.337 | 0.522 | 0.031 | 0.059 |
| Random forest, no PageValues | 0.374 | 0.330 | 0.665 | 0.441 |
| Logistic regression, reduced | 0.323 | 0.417 | 0.013 | 0.025 |
| Random forest, reduced | 0.346 | 0.297 | 0.613 | 0.400 |
| Dummy prior | 0.156 | 0.000 | 0.000 | 0.000 |

The CV-selected full forest has test average precision 0.746 (95% conditional
bootstrap interval 0.704–0.785). Its paired AP advantage over full logistic
regression has interval 0.046–0.119. Class-stratified bootstrap intervals condition
on fitted models and do not include retraining uncertainty. AP is the weighted
precision summary, not trapezoidal precision-recall area.

The main finding is strong dependence on `PageValues`. Its construction and
availability require review before any operational claim. Removing it does not
prove that other session summaries are available early in a visit. The reduced
subset was specified before experiments and is not an optimized feature selection.
New and returning visitors differ descriptively; no causal claim is supported.
The `Other` test subgroup has no purchases: its recall is undefined, although
CSV exports use the numerical `zero_division=0` convention.

Reviewable outputs:

- [Final report (Word)](reports/final_report.docx),
  [PDF export](reports/final_report.pdf), and
  [plain-text version](reports/final_report.txt). The older
  `final_report_rough_draft.*` files are superseded.
- [Test scores](reports/test_metrics.csv), [all tuning candidates](reports/cv_results.csv),
  [uncertainty intervals](reports/bootstrap_intervals.csv), and
  [visitor comparisons](reports/visitor_metrics.csv).
- [Model comparison](reports/figures/model_comparison.png),
  [precision-recall curves](reports/figures/precision_recall.png),
  [ROC curves](reports/figures/roc.png),
  [confusion matrices](reports/figures/confusion_matrices.png), and
  [permutation importance](reports/figures/feature_importance.png).
- [Run metadata](reports/run_metadata.json), [split manifest](reports/split_manifest.csv),
  and [held-out probabilities](reports/test_predictions.csv).

The Word draft uses 12-point Times New Roman, double-spaced body text, one-inch
margins, page numbers, references, and a contribution appendix. It is arranged
as a ten-page draft plus appendix; final pagination and APA reference typography
need review in Word. Individual contributions remain explicitly unconfirmed where
the repository does not document them. Presentation slides and the team recording
are still outstanding and were outside this implementation request.

AI assistance: OpenAI Codex assisted with design, implementation, execution,
evaluation, visualizations, and the rough report on December 3, 2026. Experimental
results were generated by actual local runs. Team members must review and
understand the work, revise the draft, and confirm individual contributions before
submission. No changes were published or submitted externally by this workflow.

## Project presentation

The redesigned [PowerPoint](reports/project_presentation.pptx) contains 21 main
slides plus references and a results appendix. Speaker notes provide suggested
pacing for a 20–30 minute team presentation and optional presenter handoffs.
Add the recording URL on the title slide before submission, and confirm team
roles and AI disclosures. The earlier deck is preserved as
`reports/project_presentation_original.pptx`.

View the [slide overview](reports/presentation_preview.jpg). To rebuild the
editable deck from saved results without retraining models:

```bash
python -m pip install -r requirements-report.txt
python src/build_presentation.py
```

The builder also writes slide preview images and charts to
`reports/presentation_assets/`. Preview images approximate layout; PowerPoint
remains the final authority for font wrapping and presentation rendering.

## Exploratory analysis and K-Means segmentation (December 4, 2026)

[src/run_clustering.py](src/run_clustering.py) adapts Jagan Bakkiyanathan's
notebook (`from jagan/7_1_Online_Shopper_purchasing_intention_v2.ipynb`) into a
script using the same cleaning, seed, and split. It writes exploratory charts
(`eda_pages.png`, `eda_month.png`, `eda_correlation.png`) and K-Means outputs
(`cluster_selection.png`, `cluster_purchase_rate.png`, `cluster_profiles.csv`,
`cluster_selection.csv`, `clustering_summary.json`). K-Means uses nine
standardized browsing features, excluding `PageValues` and `Revenue`, fitted on
training sessions. Silhouette selects k = 3: an engaged segment (1,295
sessions, 26.8% purchase rate), a typical segment (7,735, 15.2%), and a bounce
segment (734, 0.5%). The report and deck include these results.

AI assistance: Claude (Anthropic) refactored the notebook into the script and
updated the report and presentation builders on December 4, 2026.
