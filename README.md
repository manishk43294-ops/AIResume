# AI Resume Analyzer - Modern UI/UX Edition

An intelligent resume analysis tool built with Streamlit that uses NLP to parse resumes, predict career fields, recommend skills, and provide personalized course suggestions.

![AI Resume Analyzer](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28.0-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ Features

### For Users
- 📄 **Resume Parsing** - Extracts name, email, phone, skills, and education from PDF resumes
- 🎯 **Field Prediction** - Predicts career field (Data Science, Web Dev, Android, iOS, UI/UX)
- 💡 **Skill Recommendations** - Suggests relevant skills to add to your resume
- 📚 **Course Suggestions** - Recommends courses and certificates based on predicted field
- 📊 **Resume Scoring** - Calculates a score based on key sections (objective, experience, projects, etc.)
- 🎁 **Bonus Content** - Resume tips videos and interview preparation content

### For Admins
- 📈 **Dashboard Analytics** - View user statistics and feedback
- 📊 **Visual Charts** - Pie charts and histograms for data visualization
- 📋 **Data Export** - Download user data as CSV
- 🌍 **Geographic Insights** - See user distribution by location

### Modern UI/UX Improvements
- 🎨 Beautiful gradient background
- 🃏 Card-based layout with shadows
- 📱 Responsive design
- ✨ Smooth animations and transitions
- 🎯 Clean, modern typography

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- MySQL Server
- Git (optional)

### Step 1: Clone or Download
```bash
# If using git
git clone <your-repo-url>
cd AI-Resume-Analyzer
```

Or simply copy all files to your project directory.

### Step 2: Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
cd App
pip install -r requirements.txt
```

### Step 4: Download spaCy Model
```bash
python -m spacy download en_core_web_sm
```

### Step 5: Setup MySQL Database

1. Start your MySQL server
2. Create a database named `cv`:
```sql
CREATE DATABASE cv;
```

3. Update database credentials in `App/App.py` (search for `init_connection()`):
```python
pymysql.connect(
    host='localhost',
    user='root',
    password='YOUR_PASSWORD',  # Change this
    db='cv',
)
```

### Step 6: Run the Application
```bash
streamlit run App.py
```

The app will open in your default browser at `http://localhost:8501`

## 📁 Project Structure

```
AI-Resume-Analyzer/
├── App/
│   ├── App.py              # Main Streamlit application
│   ├── requirements.txt    # Python dependencies
│   └── Courses.py          # Course recommendations data
├── pyresparser/
│   ├── __init__.py         # Package initialization
│   ├── resume_parser.py    # Resume parsing logic
│   └── utils.py            # Utility functions
├── Logo/
│   └── README.md           # Logo placeholder
├── Uploaded_Resumes/       # Temporary storage for uploaded resumes
└── README.md               # This file
```

## 🎯 Usage

### As a User
1. Select **👤 User** from the sidebar
2. Fill in your name, email, and mobile number
3. Upload your resume in PDF format
4. View the analysis:
   - Extracted personal information
   - Experience level detection
   - Skills analysis
   - Field prediction
   - Recommended skills
   - Course suggestions
   - Resume score with breakdown

### As an Admin
1. Select **🔐 Admin** from the sidebar
2. Login with:
   - Username: `admin`
   - Password: `admin@resume-analyzer`
3. View dashboard with:
   - User metrics
   - Analytics charts
   - Data tables
   - Export options

### Submit Feedback
1. Select **💬 Feedback** from the sidebar
2. Fill in the feedback form
3. Submit your rating and comments

## 🛠️ Technologies Used

- **Frontend:** Streamlit
- **Backend:** Python 3.8+
- **NLP:** spaCy, NLTK
- **Database:** MySQL (via PyMySQL)
- **Visualization:** Plotly, Pandas
- **PDF Parsing:** pdfminer3

## 🔧 Configuration

### Database Settings
Edit the `init_connection()` function in `App.py`:

```python
@st.cache_resource
def init_connection():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='YOUR_PASSWORD',
        db='cv',
        cursorclass=pymysql.cursors.DictCursor
    )
```

### Adding New Courses
Edit `App/Courses.py` to add or modify course recommendations:

```python
ds_course = [
    ("Course Name", "Course URL"),
    # Add more courses here
]
```

### Customizing Skills
Edit the `extract_skills()` function in `pyresparser/utils.py` to add more skills to detect.

## 🐛 Troubleshooting

### Database Connection Error
- Ensure MySQL server is running
- Check credentials in `App.py`
- Verify the `cv` database exists

### Module Not Found Error
```bash
pip install -r requirements.txt
```

### PDF Not Parsing
- Ensure the PDF is not password-protected
- Check if pdfminer3 is installed correctly

### spaCy Model Error
```bash
python -m spacy download en_core_web_sm
```

## 📝 License

MIT License - Feel free to use this project for learning and commercial purposes.

## 👨‍💻 Author

**Deepak Padhi**
- Portfolio: https://dnoobnerd.netlify.app/
- LinkedIn: https://www.linkedin.com/in/mrbriit/

## 🤝 Contributing

Contributions are welcome! Feel free to:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 🙏 Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- NLP powered by [spaCy](https://spacy.io/) and [NLTK](https://www.nltk.org/)
- Course data from various online learning platforms

---

**Made with ❤️ using AI assistance**
