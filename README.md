# Konstruktionslehre 2 / Mechanical Design 2

### Project Team Contribution

This project was collaboratively carried out by our group of three. I was primarily responsible for developing the Python code and composing the LaTeX documentation. Paul Eric Gardt and Leonard Mirtschin focused mainly on preparing the technical sketches and CAD drawings, contributing their expertise to ensure a solid design foundation. Nonetheless, all team members supported each other across tasks to produce a comprehensive and high-quality project.

---

This repository presents our solution to the Mechanical Design 2 homework/project.

The Python notebook contains code for nearly all physics and mechanics-based calculations. Some sections, like shaft-hub connections, are excluded as they rely on the technical drawing or CAD software.

No university-submitted documents are included for copyright reasons. This repository is not intended for downloading or plagiarism but should inspire you to develop your own—ideally better—solutions. For mechanical engineering students, a project like this should fulfill the requirements for a good grade, provided the technical sketch is well prepared.

---

## Overview

This repository contains the computational scripts and documentation for the engineering design project focused on mechanical components such as gears, shafts, and bearings.

The entire calculation process, including formulas and theoretical foundations, is documented in the accompanying LaTeX files (in German). The code implementation is in Python, written in German, with bilingual Markdown explanations to guide readers through the methodology and results.

---

## Contents

- **Notebooks** containing step-by-step calculations for gear geometry, shaft dimensioning, forces, stresses, and load capacity verification.  
- **LaTeX documentation** detailing the mathematical and engineering principles, following DIN 743 and related standards.  
- **Tables of contents** with bilingual section headers for ease of navigation.  
- **Scripts** that perform numerical analyses, factor calculations, and validation steps.

---

## Usage

1. Open the Jupyter notebooks to explore the calculations, formulas, and results.  
2. Refer to the LaTeX documentation for in-depth understanding of the theoretical background.  
3. Modify inputs as necessary to analyze different design scenarios.  
4. Use the bilingual comments and section titles to follow the workflow smoothly.

---

## Installation and Setup

### Python Environment Setup

To run the Python notebooks and scripts, ensure you have Python 3.x installed. Recommended is to use a virtual environment or Conda environment to manage dependencies cleanly.

---

## Folder Structure
├── functions
│   ├── kraefte.py
│   ├── lagerlebensdauer.py
│   ├── runden.py
│   ├── savetolatex.py
│   ├── tragfaehigkeit.py
│   ├── units.py
│   └── zahnkraefte.py
├── latex
│   ├── additional_files
│   ├── images
│   ├── main.pdf
│   ├── main.tex
│   ├── references.bib
│   └── sections
├── main.ipynb
├── project_paths.py
├── README.md
└── setup.py

- `functions/`: Contains Python modules for different calculations (e.g., forces, shaft design, etc.).  
- `latex/`: Includes the LaTeX source for generating the PDF report. The `images/` sub-folder stores technical illustrations referenced in documentation.  
- `sections/`: PDF exports of individual sections.  
- `main.ipynb`: Main Jupyter notebook, organized in chapters corresponding to homework topics.

---

## Description of Key Components

- The main notebook is organized chapter-wise to clearly separate computational aspects from engineering rationale.  
- Each function in `functions/` is designed for a discrete calculation. Example: `kraefte.py` evaluates gear forces, while `lagerlebensdauer.py` calculates bearing life.  
- The Jupyter notebook saves critical calculation results into a CSV file during execution. The LaTeX documentation automatically reads this CSV file to incorporate up-to-date numerical values into the final PDF report. This integration ensures that any changes or recalculations in the notebook are seamlessly reflected in the compiled LaTeX document.

---

## Language Policy

It’s intentional that the code and equations remain in German, as the homework/project context requires it. Explanations, documentation, code comments, and variable names are increasingly annotated or translated in English to enhance accessibility.

---