# ROBI – AI Resume Screening Assistant
**Smart Hiring Starts with Smarter Screening.**

> An intelligent, objective, privacy-first AI recruitment assistant designed for academic demonstrations and modern hiring workflows. Built with Python, Streamlit, Scikit-learn, TF-IDF Vectorization, Cosine Similarity, and NLP skill extraction.

---

## 🌟 Key Features

1. **Adorable ROBI Mascot**: Responsive animated robot with 5 distinct emotional states (Welcome, Upload, Analyzing, Completed, Empty).
2. **Multi-Format Resume Ingestion**: Native extraction for PDF (`pypdf`), Word documents (`python-docx`), and plain text files.
3. **TF-IDF & Cosine Similarity Engine**: Vectorizes job descriptions against candidate resumes, normalizing text and filtering out English stopwords.
4. **Transparent Scoring Formula**:
   $$\text{Overall Score} = (70\% \times \text{TF-IDF Similarity}) + (30\% \times \text{Skill Coverage})$$
5. **Skill Gap Detection**: Categorizes skills into Matched Requirements, Missing Requirements (to probe in interviews), and Additional Skills.
6. **Candidate Ranking & Leaderboard**: Automatically ranks candidates from highest to lowest relevance score.
7. **One-Click CSV Export**: Download complete candidate screening reports.
8. **Ethical & Fair Hiring**: Strips demographic characteristics (age, gender, ethnicity) and operates purely as human decision-support.

---

## 🛠️ Technology Stack

- **Backend / UI**: Python 3.10+, Streamlit
- **Machine Learning / NLP**: Scikit-learn, TF-IDF Vectorizer, Cosine Similarity
- **Document Processing**: `pypdf`, `python-docx`
- **Data & Visualizations**: Pandas, Plotly Express
- **Vector Graphics & Styling**: Custom SVG Mascot, CSS3 keyframe animations

---

## 📁 Project Structure

```text
ROBI_AI_Resume_Screening/
│
├── app.py                     # Main Streamlit application
├── requirements.txt           # Dependencies
├── README.md                  # Comprehensive documentation & guide
├── .gitignore                 # Python git ignore rules
│
├── assets/                    # Graphical and CSS assets
│   ├── robi_robot.svg         # Standalone SVG robot mascot
│   ├── styles.css             # Theme stylesheet
│   └── animations.css         # Keyframe animations
│
├── modules/                   # Core modular Python packages
│   ├── __init__.py
│   ├── resume_parser.py       # PDF/DOCX/TXT text extractor
│   ├── text_preprocessor.py   # Stopword removal & regex cleaner
│   ├── skill_extractor.py     # 70+ categorized skill dictionary & matcher
│   ├── matching_engine.py     # TF-IDF, Cosine Similarity, Ranking
│   └── report_generator.py    # CSV export generator
│
└── sample_data/               # Pre-packaged test files
    ├── sample_job_description.txt
    ├── sample_resume_1.txt    # Alex Rivera (High Match ~90%)
    ├── sample_resume_2.txt    # Priya Sharma (Data Specialist ~75%)
    └── sample_resume_3.txt    # David Kim (Frontend ~48%)
```

---

## 🚀 Windows Installation & Setup Guide

### Prerequisites
- Python 3.10 or higher installed. (Ensure "Add Python to PATH" was checked during Python installation).
- Visual Studio Code installed.

### Step-by-Step Terminal Instructions

1. **Open the project folder in VS Code**:
   - Launch VS Code.
   - Go to `File` > `Open Folder...` and select `ROBI_AI_Resume_Screening`.

2. **Open the Integrated Terminal**:
   - Press ``Ctrl + ` `` (Backtick) or go to `Terminal` > `New Terminal`.

3. **Create a Python Virtual Environment**:
   ```cmd
   python -m venv venv
   ```

4. **Activate the Virtual Environment**:
   ```cmd
   venv\Scripts\activate
   ```
   *(You will see `(venv)` appear at the beginning of your terminal prompt).*

5. **Install Required Packages (Bypasses Windows Application Control)**:
   ```cmd
   python -m pip install -r requirements.txt
   ```
   *(Note: If Windows Application Control / SmartAppControl blocks `pip.exe` on Drive D:, using `python -m pip` calls the official signed Python executable directly and bypasses the block).*

6. **Run the ROBI Application**:
   ```cmd
   python -m streamlit run app.py
   ```

7. **Open your browser**:
   Streamlit will automatically open your default browser at `http://localhost:8501`.

---

## 🎬 5-Minute College Demonstration Script

When presenting to your professors or evaluators, follow this smooth walkthrough:

1. **Introduction (1 minute)**:
   - "Good morning respected professors. Today I present **ROBI**, an AI-powered resume screening assistant designed to solve high-volume recruitment bottlenecks while maintaining objectivity."
   - Point out the cute animated mascot ROBI who welcomes the user with floating and blinking animations.

2. **Uploading Resumes (1 minute)**:
   - Navigate to the **Resume Screening** tab.
   - Click the **"⚡ Load 3 Sample College Candidates"** button (or upload custom PDF/DOCX resumes).
   - Point out that ROBI immediately transitions to an excited mood with sparkling eyes!

3. **Running AI Screening (1 minute)**:
   - Click **"✨ START AI SCREENING NOW"**.
   - Show how ROBI enters the **Analyzing** mode, displaying scanning particle rings and status messages.
   - Show the completion celebration with balloons and congratulations.

4. **Reviewing Candidate Rankings (1.5 minutes)**:
   - Open **Candidate Ranking**.
   - Show candidate #1 Alex Rivera (high relevance), candidate #2 Priya Sharma, and candidate #3 David Kim.
   - Expand each profile to show:
     - Matched skills in green.
     - Missing skills in yellow (topics to probe during an interview).
     - Interactive Plotly score breakdown chart.
   - Click **Download CSV Screening Report** to show the downloaded file.

5. **Explaining the Algorithm & Ethics (30 seconds)**:
   - Navigate to the **About Project** tab to show the mathematical formulas for TF-IDF and Cosine Similarity, and explain the fairness/privacy-first architecture.

---

## 🎓 Top 10 Viva / Oral Examination Questions & Answers

### 1. What is TF-IDF and why is it used here?
**Answer**: TF-IDF stands for Term Frequency-Inverse Document Frequency. It evaluates the importance of a word in a document relative to a corpus. 
- **TF (Term Frequency)** measures how often a word occurs in a resume.
- **IDF (Inverse Document Frequency)** reduces the weight of ubiquitous terms (e.g., "skills", "experience", "work") and increases the weight of rare, distinctive technical keywords (e.g., "Kubernetes", "PyTorch").

### 2. Why use Cosine Similarity instead of Euclidean Distance?
**Answer**: Euclidean distance measures geometric distance between vector endpoints, which means a lengthy 5-page resume with repetitive text would be penalized simply because of length. Cosine similarity calculates the cosine of the angle between two vectors:
$$\cos(\theta) = \frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\|_2 \|\mathbf{B}\|_2}$$
It measures contextual orientation rather than document length, ensuring fair comparison between 1-page and multi-page resumes.

### 3. What is the transparent scoring formula in ROBI?
**Answer**:
$$\text{Overall Score} = (0.70 \times \text{TF-IDF Similarity}) + (0.30 \times \text{Skill Coverage})$$
Where Skill Coverage is:
$$\text{Skill Coverage} = \left(\frac{\text{Matched Required Skills}}{\text{Total Required Skills}}\right) \times 100$$
This ensures the candidate matches both the overall contextual narrative (TF-IDF) and explicit mandatory tools (Skill Coverage).

### 4. What happens if no required skills are extracted from the Job Description?
**Answer**: The system detects that required skills are zero and gracefully computes the overall score based purely on TF-IDF cosine similarity, preventing division-by-zero errors and displaying an explanatory note.

### 5. How does ROBI parse different file formats?
**Answer**:
- For `.pdf`, it uses `pypdf`'s `PdfReader` to extract stream text page-by-page.
- For `.docx`, it uses `python-docx` to read paragraphs and table cells.
- For `.txt`, it decodes the raw byte streams with UTF-8 and Latin-1 fallbacks.

### 6. Can an applicant cheat the system by putting white text keywords in the resume?
**Answer**: While basic keyword matchers fall victim to "keyword stuffing", ROBI's TF-IDF engine balances term frequency against document length (sublinear TF normalization). Additionally, ROBI functions as a decision-support tool where the human recruiter verifies candidate details and notes before an interview.

### 7. How does the application prevent gender and racial bias?
**Answer**: ROBI does not extract or process demographic features such as gender, age, photo, marital status, or nationality. It strictly compares professional technical text against job competencies.

### 8. What are the limitations of this project?
**Answer**:
1. Keyword synonym matching can miss unconventional phrasing for similar skills.
2. It evaluates stated competencies in the text rather than verifying candidate authenticity.
3. Optical Character Recognition (OCR) is not yet included for scanned image-only PDFs.

### 9. What are future enhancements for ROBI?
**Answer**:
1. Integration with dense semantic embedding models (e.g., BERT or Sentence-Transformers).
2. Tesseract OCR integration for scanned resumes.
3. Automated scheduling of candidate interviews via calendar APIs.

### 10. How does the animated mascot change its expressions?
**Answer**: The mascot is constructed using reactive SVG graphics. Depending on the state variable (`welcome`, `upload`, `analyzing`, `completed`, `empty`), dynamic SVG elements (eyes, smile, particle scanner, animations) are conditionally rendered.

---

## 📜 License
MIT License – Built for academic education and recruitment innovation.
