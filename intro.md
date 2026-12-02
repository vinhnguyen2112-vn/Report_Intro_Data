# arXiv Project 

## About this book

This book is the report of out project. It grows with the project: each milestone adds new section to the same book, so early results stay visible and accessible and the whole story can be read in one place.

The project builds a pipeline that collects arXiv papers together with the metadata of their references. In this project, we focus on the papers of arXiv. The pipeline consists of three main stages: (1) collecting arXiv sources and querying Semantic Scholar for their reference metadata, (2) parsing the LaTeX source files into structured tables and standardizing the metadata, and (3) matching citations to build a citation network and releasing the final dataset for downstream machine learning tasks.

The dataset we are building is a large-scale, structured, and standardized dataset of arXiv papers and their references. It will be used to examine the publication trends, recommend related papers, analyze citation networks, and support various data analysis and machine learning tasks in the field of scientific research.

## How the numbers in this book are produced
 
The Milestone 1 crawler records run summaries and benchmark data in the source repository. The report uses copies of those artifacts under `data/milestone1/`.

The notebooks use the saved data to produce tables and figures. Some plots are static and others are interactive. Jupyter Book can reuse saved notebook outputs. After updating the data, rerun the relevant notebooks and build the report. The build does not send crawl requests.


## Team Members

| Full Name | Student ID 
| :--- | :--- 
| Nguyễn Vĩnh Nguyên | 24127470
| Trương Phan Minh Hằng | 24127033 
| Huỳnh Thị Yến Vy| 24127594 
| Nguyễn Trần Trọng Nhân | 24127092 

## Repository Links

* **Source Code Repository:** [GitHub - Group Code Repo](https://github.com/bamibosua/Project_IntroData.git)
* **Jupyter Book Repository:** [GitHub - Report Pages Repo](https://github.com/vinhnguyen2112-vn/Report_Intro_Data)

---

## Milestone Status

| Milestone | Description | Status | Key Deliverables |
| :--- | :--- | :--- | :--- |
| **Milestone 1** | arXiv Data Crawling & Reference Extraction | Completed | LaTeX source extraction, version tracking, Semantic Scholar reference harvesting. |
| **Milestone 2** | Structural Parsing & Corpus Standardization | In Progress | Parsing TeX files into structured tables, metadata cleaning. |
| **Milestone 3** | Citation Matching & Final Dataset Release | Upcoming | Citation network analysis, downstream ML tasks, Hugging Face dataset publication. |
