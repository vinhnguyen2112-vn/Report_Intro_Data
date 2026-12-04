# arXiv Project 

## About this book

This book is the report of out project. It grows with the project: each milestone adds new section to the same book, so early results stay visible and accessible and the whole story can be read in one place.

The project builds a pipeline that collects arXiv papers together with the metadata of their references. In this project, we focus on the papers of arXiv. The pipeline consists of three main stages: (1) collecting arXiv sources and querying Semantic Scholar for their reference metadata, (2) parsing the LaTeX source files into structured tables and standardizing the metadata, and (3) matching citations to build a citation network and releasing the final dataset for downstream machine learning tasks.

The dataset we are building is a large-scale, structured, and standardized dataset of arXiv papers and their references. It will be used to examine the publication trends, recommend related papers, analyze citation networks, and support various data analysis and machine learning tasks in the field of scientific research.

## How the numbers in this book are produced
 
The numbers in this book are produced by the code in the `src` folder. The code is organized into three main stages, corresponding to the three milestones of the project. Each stage has its own set of scripts and notebooks that perform specific tasks, such as crawling arXiv data, parsing LaTeX files, and matching citations.

When we compile the `src` folder, the output of the code is the numbers and statistics that are presented in this book. 


## Team Members

| Full Name | 
| :--- | 
| Nguyễn Vĩnh Nguyên |
| Trương Phan Minh Hằng |
| Huỳnh Thị Yến Vy| 
| Nguyễn Trần Trọng Nhân |

## Repository Links

* **Source Code Repository:** [GitHub - Group Code Repo](https://github.com/bamibosua/Project_IntroData.git)
* **Jupyter Book Repository:** [GitHub - Report Pages Repo](https://github.com/vinhnguyen2112-vn/Report_Intro_Data)

---

## Milestone Status

| Milestone | Description | Status | Key Deliverables |
| :--- | :--- | :--- | :--- |
| **Milestone 1** | arXiv Data Crawling & Reference Extraction | Completed | LaTeX source extraction, version tracking, Semantic Scholar reference harvesting. |
| **Milestone 2** | Structural Parsing & Corpus Standardization | Completed | Parsing TeX files into structured tables, metadata cleaning. |
| **Milestone 3** | Citation Matching & Final Dataset Release | Completed | Citation network analysis, downstream ML tasks, Hugging Face dataset publication. |
