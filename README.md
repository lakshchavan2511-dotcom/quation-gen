# 🎓 ExamForge AI
### Smart Question Paper Generator

ExamForge AI is an automated syllabus analysis and question paper generation platform built using Python and Streamlit.

## 🚀 Features

- Admin login system
- PDF syllabus upload
- Automatic syllabus text extraction
- NLP-based topic analysis
- Topic importance scoring
- Unit-wise question generation
- Multiple-choice questions with four options
- 5-mark and 10-mark descriptive questions
- Downloadable question paper PDF
- Previous question paper history
- Admin analytics dashboard
- Interactive Plotly charts
- Modern glassmorphism UI

## 🧠 Question Generation Pattern

| Unit | Question Type | Quantity |
|---|---|---:|
| Unit I | MCQ | 6 |
| Unit II | 10-mark questions | 2 |
| Unit III | 5-mark questions | 3 |

Unit III contains two compulsory questions and one optional question.

## 🛠️ Technologies Used

- Python
- Streamlit
- HTML
- CSS
- Scikit-learn
- NumPy
- Pandas
- Plotly
- SQLite
- ReportLab
- PyPDF

## 📂 Project Structure

```text
ExamForge-AI/
│
├── app.py
├── analyzer.py
├── question_generator.py
├── pdf_export.py
├── database.py
├── auth.py
├── dashboard.py
├── requirements.txt
├── README.md
│
└── .streamlit/
    └── config.toml
```

## ▶️ Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
streamlit run app.py
```

## 🔐 Demo Login

Username: laksh

Password: laksh

Change the default credentials before using the application beyond testing.

## ☁️ Deployment

Deploy using Streamlit Community Cloud.

Main file: `app.py`

## ⚠️ Project Limitations

- Uses NLP-based topic extraction and templates, not a trained generative AI model.
- Importance scores are heuristic estimates, not verified exam predictions.
- Scanned PDFs requiring OCR are not supported.
- SQLite storage on Streamlit Cloud may not be persistent.

## 👨‍💻 Project

**ExamForge AI – Smart Question Paper Generator**

Developed using Python and Streamlit.
