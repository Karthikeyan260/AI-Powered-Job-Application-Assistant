# 🤖 AI-Powered Job Application Assistant

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://your-app-name.streamlit.app)

A comprehensive AI-powered tool that helps job seekers optimize their resumes, generate personalized cover letters, and analyze job compatibility using Google Gemini 2.0 Flash.

## 🚀 Live Demo

**Try it now:** [https://ai-powered-job-application-assistant.streamlit.app/](https://ai-powered-job-application-assistant.streamlit.app/)

> **Note:** You'll need a Google Gemini API key to use the application. Get one free from [Google AI Studio](https://makersuite.google.com/app/apikey).

## ✨ Features

- **📄 Resume Analysis & Optimization**: AI-powered resume analysis with job-specific recommendations
- **🎯 Job Matching**: Compatibility scoring between candidate profiles and job requirements  
- **✍️ Cover Letter Generation**: Personalized, compelling cover letters tailored to specific roles
- **📈 Skill Gap Analysis**: Identification of missing skills with actionable learning recommendations
- **📊 Progress Tracking**: Historical analysis and trend visualization
- ** Interactive Web Interface**: User-friendly Streamlit interface
- **📂 Multi-format Support**: PDF, DOCX, and text file processing

## 🛠️ Technology Stack

- **AI Engine**: Google Gemini 2.0 Flash for natural language processing
- **Frontend**: Streamlit for interactive web interface
- **Visualization**: Plotly for dynamic charts and graphs
- **Document Processing**: PyPDF2 and python-docx for file handling
- **Text Analysis**: scikit-learn for NLP tasks
- **Data Storage**: Local JSON files for user data and history

## 🚀 Quick Start

### Option 1: Use the Live App (Recommended)
1. Visit [https://ai-powered-job-application-assistant.streamlit.app/](https://ai-powered-job-application-assistant.streamlit.app/)
2. Get your Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
3. Enter your API key in the sidebar
4. Start optimizing your job applications!

### Option 2: Run Locally
```bash
# Clone the repository
git clone https://github.com/Karthikeyan260/AI-Powered-Job-Application-Assistant.git
cd AI-Powered-Job-Application-Assistant

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

### Option 3: One-Click Deploy to Streamlit Cloud
1. Fork this repository
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Deploy from your forked repository
5. Add your Gemini API key to the app secrets

## 🔑 API Key Setup

### For Local Development:
Enter your API key directly in the sidebar when running the app.

### For Streamlit Cloud:
1. Go to your app dashboard on [share.streamlit.io](https://share.streamlit.io)
2. Click "Manage app" → "Settings" → "Secrets"
3. Add the following:
```toml
[general]
GEMINI_API_KEY = "your_actual_gemini_api_key_here"
```

## 📖 Usage Guide

### 1. Profile Setup
- Navigate to **Profile Setup** in the sidebar
- Fill in your personal information (name, email, experience)
- Upload your resume (PDF, DOCX, or paste text)
- List your skills (comma-separated)
- Save your profile

### 2. Job Analysis
- Go to **Job Analysis & Optimization**
- Select your user profile
- Enter the job title and company name
- Paste the complete job description
- Click **Analyze Job Fit** to get AI-powered insights

### 3. View Results
- **Overview Metrics**: Resume score, job match score, skill gaps
- **AI Recommendations**: Specific suggestions for improvement
- **Optimized Documents**: Generated cover letter ready to send
- **Learning Resources**: Courses and skills to develop

### 4. Track Progress
- Visit **History** to see your analysis timeline
- Compare different job applications
- Monitor improvement over time

## 📁 Project Structure

```
├── app.py                          # Main Streamlit application entry point
├── ai_job_assistant_minimal.py     # Core application logic
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── .streamlit/
│   ├── config.toml                 # Streamlit configuration
│   └── secrets.toml.template       # Secrets template
├── .gitignore                      # Git ignore rules
└── data/                           # Auto-created for user data (local only)
    ├── users.json
    └── analysis_history.json
```

## 🎯 Expected Results

After using this assistant, users will have:
- ✅ **Optimized resumes** tailored to specific job requirements
- ✅ **Personalized cover letters** that stand out to employers
- ✅ **Clear skill gap analysis** with actionable learning plans
- ✅ **Job compatibility scores** to prioritize applications
- ✅ **Progress tracking** to measure improvement over time

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Gemini** for powerful AI capabilities
- **Streamlit** for the amazing web framework
- **Open Source Community** for incredible libraries and tools

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/Karthikeyan260/AI-Powered-Job-Application-Assistant/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Karthikeyan260/AI-Powered-Job-Application-Assistant/discussions)
- **Documentation**: Available in the app's help sections

---

**🎯 Transform your job search with AI-powered optimization!**

Made with ❤️ by [Karthikeyan](https://github.com/Karthikeyan260)

## 📖 Usage Guide

### 1. Profile Setup
- Navigate to **Profile Setup** in the sidebar
- Fill in your personal information (name, email, experience)
- Upload your resume (PDF, DOCX, or paste text)
- Optionally upload your cover letter
- List your skills (comma-separated)
- Save your profile

### 2. Job Analysis
- Go to **Job Analysis & Optimization**
- Select your user profile
- Enter the job title and company name
- Paste the complete job description
- Click **Analyze Job Fit** to get AI-powered insights

### 3. View Results
- **Overview Metrics**: Resume score, job match score, skill gaps
- **Visual Analysis**: Interactive charts and graphs
- **Skill Gap Analysis**: Missing skills with learning recommendations
- **Optimized Documents**: Generated cover letter and resume suggestions
- **Learning Resources**: Specific courses and practice projects

### 4. Track Progress
- Visit **History** to see your analysis timeline
- View trends in your scores over time
- Compare different job applications

## 🎯 Multi-Agent Architecture

The system uses specialized AI agents orchestrated by LangGraph:

1. **Resume Analyzer Agent**: Extracts key skills, achievements, and experience
2. **Job Matching Agent**: Compares candidate profile against job requirements
3. **Cover Letter Optimizer Agent**: Generates personalized, role-specific content
4. **Skill Gap Analyzer**: Identifies missing skills and recommends learning paths

## 📁 File Structure

```
ai_job_assistant.py     # Main application file (single file solution)
requirements.txt        # Python dependencies
README.md              # This file
data/                  # Auto-created directory for user data
├── users.json         # User profiles
└── analysis_history.json  # Analysis history
```

## 🔧 Configuration Options

### Environment Variables (Optional)
Create a `.env` file for additional configuration:
```
GEMINI_API_KEY=your_api_key_here
DATA_DIRECTORY=./data
MAX_FILE_SIZE=10MB
```

### Customization
- Modify skill keywords in `DocumentProcessor.extract_skills_from_text()`
- Adjust AI prompts in agent classes for different analysis styles
- Add new visualization types in `VisualizationManager`

## 📊 Sample Workflow

1. **User uploads resume and job description**
2. **LangGraph orchestrates multi-agent workflow**:
   - Resume analysis for key skills and achievements
   - Job matching against requirements
   - Cover letter optimization
   - Skill gap identification
3. **Gemini 2.0 Flash generates recommendations**
4. **Results compiled into actionable format**:
   - Optimized resume and cover letter
   - Skill gap report with learning resources
   - Job match score and recommendations

## 🎨 Features Showcase

### Interactive Visualizations
- **Job Match Gauge**: Visual compatibility score
- **Skills Radar Chart**: Current vs required skills comparison
- **Skill Gap Bar Chart**: Missing skills analysis
- **Progress Trends**: Historical performance tracking

### AI-Powered Insights
- **Resume Optimization**: Specific suggestions for improvement
- **Keyword Matching**: Alignment with job requirements
- **Cover Letter Generation**: Personalized and compelling content
- **Learning Recommendations**: Targeted skill development paths

## 🔒 Privacy & Security

- All data stored locally on your machine
- No sensitive information sent to external servers (except AI API calls)
- User profiles and analysis history kept private
- API keys handled securely during session only

## 🚀 Future Enhancements

- **LinkedIn Integration**: Direct profile import and optimization
- **Interview Preparation**: AI-powered interview questions and answers
- **Portfolio Analysis**: GitHub and project portfolio evaluation
- **Salary Negotiation**: Market-based compensation guidance
- **Industry-Specific Templates**: Tailored recommendations by field
- **Team Collaboration**: Share insights with career coaches
- **Mobile App**: Native mobile application
- **Voice Interface**: Voice-powered interaction

## 🛠️ Troubleshooting

### Common Issues

1. **API Key Error**:
   - Ensure your Gemini API key is valid
   - Check your API quota and billing settings

2. **File Upload Issues**:
   - Supported formats: PDF, DOCX, TXT
   - Maximum file size: 10MB
   - Ensure files are not password-protected

3. **Installation Problems**:
   - Use Python 3.8 or higher
   - Install dependencies in a virtual environment
   - Check internet connection for package downloads

4. **Performance Issues**:
   - Large documents may take longer to process
   - Consider summarizing very long job descriptions
   - Clear browser cache if interface is slow

### Error Messages
- **"Analysis failed"**: Check API key and internet connection
- **"No user profiles found"**: Set up your profile first
- **"File processing error"**: Ensure file format is supported

## 📞 Support

For issues and questions:
1. Check this README file
2. Review error messages in the application
3. Ensure all requirements are properly installed
4. Verify your API key is working

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **Google Gemini** for powerful AI capabilities
- **LangGraph** for workflow orchestration
- **Streamlit** for rapid web app development
- **Open Source Community** for amazing libraries and tools

## ⭐ Contributing

This is a single-file application designed for simplicity. To contribute:
1. Fork the project
2. Make your changes to `ai_job_assistant.py`
3. Test thoroughly
4. Submit a pull request with detailed description

---

**Made with ❤️ by AI Assistant | August 26, 2025**
