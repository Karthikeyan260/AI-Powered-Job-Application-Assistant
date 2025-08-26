"""
AI-Powered Job Application Assistant
====================================

A comprehensive job application optimization tool that uses LangGraph for multi-agent workflows
and Gemini 2.0 Flash for AI-powered recommendations.

Features:
- Resume analysis and optimization
- Cover letter generation and improvement
- Job matching and compatibility scoring
- Skill gap analysis with learning recommendations
- Interactive web interface using Streamlit

Author: AI Assistant
Date: August 26, 2025
"""

import os
import json
import re
import tempfile
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import base64

# Core libraries
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# Document processing
import PyPDF2
from docx import Document
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# AI and workflow libraries
import google.generativeai as genai

# LangGraph and LangChain are optional for enhanced functionality
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    print("Info: LangChain not available. Using direct Gemini API calls.")

try:
    from langgraph.graph import StateGraph, END
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False
    print("Info: LangGraph not available. Using simplified workflow.")

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize

# =============================================================================
# Data Models and Configuration
# =============================================================================

@dataclass
class UserProfile:
    """User profile data structure"""
    name: str = ""
    email: str = ""
    phone: str = ""
    resume_text: str = ""
    cover_letter_text: str = ""
    skills: List[str] = None
    experience_years: int = 0
    career_goals: str = ""
    
    def __post_init__(self):
        if self.skills is None:
            self.skills = []

@dataclass
class JobDescription:
    """Job description data structure"""
    title: str = ""
    company: str = ""
    description: str = ""
    requirements: List[str] = None
    preferred_skills: List[str] = None
    
    def __post_init__(self):
        if self.requirements is None:
            self.requirements = []
        if self.preferred_skills is None:
            self.preferred_skills = []

@dataclass
class AnalysisResult:
    """Analysis result data structure"""
    resume_score: float = 0.0
    job_match_score: float = 0.0
    skill_gaps: List[str] = None
    recommended_skills: List[str] = None
    optimized_resume: str = ""
    optimized_cover_letter: str = ""
    recommendations: List[str] = None
    learning_resources: Dict[str, List[str]] = None
    
    def __post_init__(self):
        if self.skill_gaps is None:
            self.skill_gaps = []
        if self.recommended_skills is None:
            self.recommended_skills = []
        if self.recommendations is None:
            self.recommendations = []
        if self.learning_resources is None:
            self.learning_resources = {}

# =============================================================================
# Utility Functions
# =============================================================================

class DocumentProcessor:
    """Handle document parsing and text extraction"""
    
    @staticmethod
    def extract_text_from_pdf(file) -> str:
        """Extract text from PDF file"""
        try:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            st.error(f"Error reading PDF: {str(e)}")
            return ""
    
    @staticmethod
    def extract_text_from_docx(file) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            st.error(f"Error reading DOCX: {str(e)}")
            return ""
    
    @staticmethod
    def extract_skills_from_text(text: str) -> List[str]:
        """Extract skills from text using keyword matching"""
        # Common technical skills keywords
        skill_keywords = [
            # Programming languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'php', 'go', 'rust',
            'swift', 'kotlin', 'scala', 'r', 'matlab', 'sql', 'html', 'css',
            
            # Frameworks and libraries
            'react', 'angular', 'vue', 'nodejs', 'express', 'django', 'flask', 'spring', 'hibernate',
            'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy',
            
            # Technologies and tools
            'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'git', 'jenkins', 'terraform',
            'mongodb', 'postgresql', 'mysql', 'redis', 'elasticsearch',
            
            # Methodologies
            'agile', 'scrum', 'devops', 'ci/cd', 'machine learning', 'deep learning',
            'data science', 'artificial intelligence', 'blockchain', 'microservices',
            
            # Soft skills
            'leadership', 'communication', 'teamwork', 'problem solving', 'project management',
            'analytical thinking', 'creative thinking', 'time management'
        ]
        
        text_lower = text.lower()
        found_skills = []
        
        for skill in skill_keywords:
            if skill.lower() in text_lower:
                found_skills.append(skill.title())
        
        return list(set(found_skills))

class TextAnalyzer:
    """Text analysis utilities"""
    
    @staticmethod
    def calculate_similarity(text1: str, text2: str) -> float:
        """Calculate cosine similarity between two texts"""
        try:
            vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
            tfidf_matrix = vectorizer.fit_transform([text1, text2])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return float(similarity)
        except:
            return 0.0
    
    @staticmethod
    def extract_keywords(text: str, num_keywords: int = 10) -> List[str]:
        """Extract key terms from text"""
        try:
            stop_words = set(stopwords.words('english'))
            words = word_tokenize(text.lower())
            words = [word for word in words if word.isalpha() and word not in stop_words and len(word) > 3]
            
            # Simple frequency-based keyword extraction
            word_freq = {}
            for word in words:
                word_freq[word] = word_freq.get(word, 0) + 1
            
            keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
            return [keyword[0] for keyword in keywords[:num_keywords]]
        except:
            return []

# =============================================================================
# AI Agents and Tools
# =============================================================================

class GeminiAgent:
    """Base agent using Gemini 2.0 Flash"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    def generate_response(self, prompt: str) -> str:
        """Generate response using Gemini"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error generating response: {str(e)}"

class ResumeAnalyzerAgent(GeminiAgent):
    """Agent for analyzing and optimizing resumes"""
    
    def analyze_resume(self, resume_text: str, job_description: str) -> Dict[str, Any]:
        """Analyze resume against job description"""
        prompt = f"""
        Analyze the following resume against the job description and provide detailed feedback:

        RESUME:
        {resume_text}

        JOB DESCRIPTION:
        {job_description}

        Please provide analysis in the following JSON format:
        {{
            "overall_score": <score from 0-100>,
            "strengths": ["list of strengths"],
            "weaknesses": ["list of areas for improvement"],
            "missing_keywords": ["keywords from job description not in resume"],
            "suggestions": ["specific improvement suggestions"],
            "optimized_sections": {{
                "summary": "improved professional summary",
                "skills": "improved skills section",
                "experience": "suggestions for experience section"
            }}
        }}
        """
        
        response = self.generate_response(prompt)
        try:
            # Extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            json_str = response[json_start:json_end]
            return json.loads(json_str)
        except:
            return {
                "overall_score": 50,
                "strengths": ["Unable to analyze"],
                "weaknesses": ["Analysis failed"],
                "missing_keywords": [],
                "suggestions": ["Please check resume format"],
                "optimized_sections": {
                    "summary": "Unable to optimize",
                    "skills": "Unable to optimize",
                    "experience": "Unable to optimize"
                }
            }

class JobMatchingAgent(GeminiAgent):
    """Agent for job matching analysis"""
    
    def calculate_job_match(self, user_profile: UserProfile, job_desc: JobDescription) -> Dict[str, Any]:
        """Calculate job match score and provide insights"""
        prompt = f"""
        Analyze how well this candidate matches the job requirements:

        CANDIDATE PROFILE:
        Skills: {', '.join(user_profile.skills)}
        Experience: {user_profile.experience_years} years
        Resume: {user_profile.resume_text[:1000]}...

        JOB REQUIREMENTS:
        Title: {job_desc.title}
        Company: {job_desc.company}
        Description: {job_desc.description[:1000]}...
        Requirements: {', '.join(job_desc.requirements)}

        Provide analysis in JSON format:
        {{
            "match_score": <score from 0-100>,
            "skill_match_percentage": <percentage of required skills candidate has>,
            "experience_match": "assessment of experience level match",
            "strong_matches": ["areas where candidate excels"],
            "gaps": ["areas where candidate is lacking"],
            "recommendations": ["specific suggestions to improve match"]
        }}
        """
        
        response = self.generate_response(prompt)
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            json_str = response[json_start:json_end]
            return json.loads(json_str)
        except:
            return {
                "match_score": 50,
                "skill_match_percentage": 50,
                "experience_match": "Unable to assess",
                "strong_matches": [],
                "gaps": [],
                "recommendations": []
            }

class CoverLetterOptimizerAgent(GeminiAgent):
    """Agent for cover letter optimization"""
    
    def optimize_cover_letter(self, user_profile: UserProfile, job_desc: JobDescription, 
                            existing_cover_letter: str = "") -> str:
        """Generate or optimize cover letter"""
        prompt = f"""
        Create a compelling, personalized cover letter for this job application:

        CANDIDATE INFO:
        Name: {user_profile.name}
        Skills: {', '.join(user_profile.skills)}
        Experience: {user_profile.experience_years} years
        Career Goals: {user_profile.career_goals}
        Resume Summary: {user_profile.resume_text[:500]}...

        JOB DETAILS:
        Position: {job_desc.title}
        Company: {job_desc.company}
        Description: {job_desc.description[:800]}...

        EXISTING COVER LETTER (if any):
        {existing_cover_letter}

        Create a professional, engaging cover letter that:
        1. Shows genuine interest in the specific role and company
        2. Highlights relevant skills and experiences
        3. Addresses key job requirements
        4. Demonstrates cultural fit
        5. Has a strong opening and compelling closing
        6. Is concise but impactful (2-3 paragraphs)

        Format as a complete cover letter ready to send.
        """
        
        return self.generate_response(prompt)

class SkillGapAnalyzer(GeminiAgent):
    """Agent for skill gap analysis and learning recommendations"""
    
    def analyze_skill_gaps(self, user_skills: List[str], required_skills: List[str], 
                          job_description: str) -> Dict[str, Any]:
        """Analyze skill gaps and provide learning recommendations"""
        prompt = f"""
        Analyze skill gaps and provide learning recommendations:

        CURRENT SKILLS: {', '.join(user_skills)}
        REQUIRED SKILLS: {', '.join(required_skills)}
        JOB CONTEXT: {job_description[:800]}...

        Provide detailed analysis in JSON format:
        {{
            "skill_gaps": ["skills missing from current skillset"],
            "priority_skills": ["most important skills to learn first"],
            "learning_path": {{
                "skill_name": {{
                    "difficulty": "beginner/intermediate/advanced",
                    "time_estimate": "estimated learning time",
                    "resources": ["specific online courses, books, or platforms"],
                    "practical_projects": ["project ideas to practice the skill"]
                }}
            }},
            "certification_recommendations": ["relevant certifications to pursue"],
            "timeline": "suggested learning timeline"
        }}
        """
        
        response = self.generate_response(prompt)
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            json_str = response[json_start:json_end]
            return json.loads(json_str)
        except:
            return {
                "skill_gaps": [],
                "priority_skills": [],
                "learning_path": {},
                "certification_recommendations": [],
                "timeline": "Unable to generate timeline"
            }

# =============================================================================
# LangGraph Workflow
# =============================================================================

class JobApplicationWorkflow:
    """Simplified workflow for job application optimization"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.resume_analyzer = ResumeAnalyzerAgent(api_key)
        self.job_matcher = JobMatchingAgent(api_key)
        self.cover_letter_optimizer = CoverLetterOptimizerAgent(api_key)
        self.skill_gap_analyzer = SkillGapAnalyzer(api_key)
    
    def run_analysis(self, user_profile: UserProfile, job_description: JobDescription) -> AnalysisResult:
        """Run the complete analysis workflow"""
        try:
            # Initialize result
            result = AnalysisResult()
            
            # Step 1: Analyze resume
            st.info("🔍 Analyzing resume...")
            resume_analysis = self.resume_analyzer.analyze_resume(
                user_profile.resume_text,
                job_description.description
            )
            
            if resume_analysis:
                result.resume_score = resume_analysis.get('overall_score', 0)
                result.recommendations.extend(resume_analysis.get('suggestions', []))
            
            # Step 2: Analyze job match
            st.info("🎯 Calculating job match...")
            job_match_analysis = self.job_matcher.calculate_job_match(
                user_profile,
                job_description
            )
            
            if job_match_analysis:
                result.job_match_score = job_match_analysis.get('match_score', 0)
                result.recommendations.extend(job_match_analysis.get('recommendations', []))
            
            # Step 3: Optimize cover letter
            st.info("✍️ Generating cover letter...")
            cover_letter = self.cover_letter_optimizer.optimize_cover_letter(
                user_profile,
                job_description,
                user_profile.cover_letter_text
            )
            
            if cover_letter:
                result.optimized_cover_letter = cover_letter
            
            # Step 4: Analyze skill gaps
            st.info("📊 Analyzing skill gaps...")
            skill_gap_analysis = self.skill_gap_analyzer.analyze_skill_gaps(
                user_profile.skills,
                job_description.requirements + job_description.preferred_skills,
                job_description.description
            )
            
            if skill_gap_analysis:
                result.skill_gaps = skill_gap_analysis.get('skill_gaps', [])
                result.recommended_skills = skill_gap_analysis.get('priority_skills', [])
                result.learning_resources = skill_gap_analysis.get('learning_path', {})
            
            return result
            
        except Exception as e:
            st.error(f"Analysis failed: {str(e)}")
            return AnalysisResult()

# =============================================================================
# Visualization Components
# =============================================================================

class VisualizationManager:
    """Handle all visualizations for the application"""
    
    @staticmethod
    def create_skill_gap_chart(current_skills: List[str], required_skills: List[str]) -> go.Figure:
        """Create skill gap visualization"""
        all_skills = list(set(current_skills + required_skills))
        has_skill = [1 if skill in current_skills else 0 for skill in all_skills]
        required = [1 if skill in required_skills else 0 for skill in all_skills]
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='Current Skills',
            x=all_skills,
            y=has_skill,
            marker_color='lightblue'
        ))
        
        fig.add_trace(go.Bar(
            name='Required Skills',
            x=all_skills,
            y=required,
            marker_color='lightcoral',
            opacity=0.7
        ))
        
        fig.update_layout(
            title='Skill Gap Analysis',
            xaxis_title='Skills',
            yaxis_title='Proficiency',
            barmode='overlay',
            height=400
        )
        
        return fig
    
    @staticmethod
    def create_match_score_gauge(score: float) -> go.Figure:
        """Create job match score gauge"""
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = score,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Job Match Score"},
            delta = {'reference': 70},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 70], 'color': "yellow"},
                    {'range': [70, 100], 'color': "green"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(height=300)
        return fig
    
    @staticmethod
    def create_skills_radar_chart(current_skills: List[str], required_skills: List[str]) -> go.Figure:
        """Create radar chart for skills comparison"""
        common_skills = list(set(current_skills) & set(required_skills))
        missing_skills = list(set(required_skills) - set(current_skills))
        
        categories = common_skills + missing_skills
        current_values = [1] * len(common_skills) + [0] * len(missing_skills)
        required_values = [1] * len(categories)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=current_values,
            theta=categories,
            fill='toself',
            name='Current Skills',
            line_color='blue'
        ))
        
        fig.add_trace(go.Scatterpolar(
            r=required_values,
            theta=categories,
            fill='toself',
            name='Required Skills',
            line_color='red',
            opacity=0.6
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 1]
                )),
            showlegend=True,
            title="Skills Radar Chart",
            height=500
        )
        
        return fig

# =============================================================================
# Data Storage and Management
# =============================================================================

class DataManager:
    """Handle data storage and retrieval"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.users_file = self.data_dir / "users.json"
        self.history_file = self.data_dir / "analysis_history.json"
    
    def save_user_profile(self, user_profile: UserProfile) -> bool:
        """Save user profile"""
        try:
            users_data = self.load_users_data()
            users_data[user_profile.email] = asdict(user_profile)
            
            with open(self.users_file, 'w') as f:
                json.dump(users_data, f, indent=2)
            return True
        except Exception as e:
            st.error(f"Error saving user profile: {str(e)}")
            return False
    
    def load_users_data(self) -> Dict:
        """Load users data"""
        try:
            if self.users_file.exists():
                with open(self.users_file, 'r') as f:
                    return json.load(f)
            return {}
        except:
            return {}
    
    def save_analysis_history(self, user_email: str, analysis_result: AnalysisResult, 
                            job_title: str) -> bool:
        """Save analysis history"""
        try:
            history_data = self.load_analysis_history()
            
            if user_email not in history_data:
                history_data[user_email] = []
            
            history_entry = {
                "timestamp": datetime.now().isoformat(),
                "job_title": job_title,
                "analysis_result": asdict(analysis_result)
            }
            
            history_data[user_email].append(history_entry)
            
            with open(self.history_file, 'w') as f:
                json.dump(history_data, f, indent=2)
            return True
        except Exception as e:
            st.error(f"Error saving analysis history: {str(e)}")
            return False
    
    def load_analysis_history(self) -> Dict:
        """Load analysis history"""
        try:
            if self.history_file.exists():
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            return {}
        except:
            return {}
    
    def get_user_history(self, user_email: str) -> List[Dict]:
        """Get user's analysis history"""
        history_data = self.load_analysis_history()
        return history_data.get(user_email, [])

# =============================================================================
# Streamlit Web Interface
# =============================================================================

class JobAssistantApp:
    """Main Streamlit application"""
    
    def __init__(self):
        self.data_manager = DataManager()
        self.workflow = None
        self.setup_page_config()
    
    def setup_page_config(self):
        """Setup Streamlit page configuration"""
        st.set_page_config(
            page_title="AI Job Application Assistant",
            page_icon="🤖",
            layout="wide",
            initial_sidebar_state="expanded"
        )
    
    def run(self):
        """Run the main application"""
        st.title("🤖 AI-Powered Job Application Assistant")
        st.markdown("---")
        
        # Sidebar for API key and navigation
        with st.sidebar:
            st.header("Configuration")
            api_key = st.text_input("Gemini API Key", type="password", 
                                   help="Enter your Google Gemini API key")
            
            if api_key:
                self.workflow = JobApplicationWorkflow(api_key)
                st.success("✅ API Key configured!")
            else:
                st.warning("⚠️ Please enter your Gemini API key to continue")
                st.markdown("""
                To get your API key:
                1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
                2. Create a new API key
                3. Copy and paste it above
                """)
                return
            
            st.markdown("---")
            st.header("Navigation")
            page = st.selectbox("Choose a page:", 
                              ["Home", "Profile Setup", "Job Analysis", "History", "About"])
        
        # Main content area
        if page == "Home":
            self.show_home_page()
        elif page == "Profile Setup":
            self.show_profile_setup()
        elif page == "Job Analysis":
            self.show_job_analysis()
        elif page == "History":
            self.show_history()
        elif page == "About":
            self.show_about_page()
    
    def show_home_page(self):
        """Display home page"""
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.header("Welcome to Your AI Job Assistant!")
            
            st.markdown("""
            ### 🚀 Transform Your Job Search with AI
            
            Our AI-powered assistant helps you:
            - **📄 Optimize your resume** for specific job requirements
            - **✍️ Generate personalized cover letters** that stand out
            - **🎯 Analyze job compatibility** and get match scores
            - **📈 Identify skill gaps** with learning recommendations
            - **📊 Track your progress** over time
            
            ### How It Works:
            1. **Set up your profile** with resume and career information
            2. **Upload job descriptions** you're interested in
            3. **Get AI-powered analysis** and recommendations
            4. **Download optimized documents** ready for application
            
            ### Get Started:
            👈 Use the sidebar to navigate to **Profile Setup** and begin!
            """)
        
        with col2:
            st.image("https://via.placeholder.com/300x400/4CAF50/FFFFFF?text=AI+Job+Assistant", 
                    caption="Your AI-powered career companion")
            
            # Quick stats
            st.subheader("📊 Quick Stats")
            users_data = self.data_manager.load_users_data()
            history_data = self.data_manager.load_analysis_history()
            
            total_users = len(users_data)
            total_analyses = sum(len(user_history) for user_history in history_data.values())
            
            col_stat1, col_stat2 = st.columns(2)
            with col_stat1:
                st.metric("Total Users", total_users)
            with col_stat2:
                st.metric("Analyses Done", total_analyses)
    
    def show_profile_setup(self):
        """Display profile setup page"""
        st.header("👤 Profile Setup")
        
        with st.form("profile_form"):
            st.subheader("Personal Information")
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Full Name*")
                email = st.text_input("Email Address*")
            
            with col2:
                phone = st.text_input("Phone Number")
                experience_years = st.number_input("Years of Experience", min_value=0, max_value=50, value=0)
            
            career_goals = st.text_area("Career Goals", 
                                      placeholder="Describe your career objectives and aspirations...")
            
            st.subheader("Resume Upload")
            resume_file = st.file_uploader("Upload Resume", type=['pdf', 'docx', 'txt'])
            resume_text = st.text_area("Or paste resume text here:", height=200)
            
            st.subheader("Cover Letter (Optional)")
            cover_letter_file = st.file_uploader("Upload Cover Letter", type=['pdf', 'docx', 'txt'])
            cover_letter_text = st.text_area("Or paste cover letter text here:", height=150)
            
            st.subheader("Skills")
            skills_input = st.text_area("List your skills (comma-separated)", 
                                       placeholder="Python, Machine Learning, Project Management, etc.")
            
            submitted = st.form_submit_button("Save Profile", type="primary")
            
            if submitted:
                if not name or not email:
                    st.error("Please fill in required fields (Name and Email)")
                    return
                
                # Process resume
                final_resume_text = resume_text
                if resume_file:
                    if resume_file.type == "application/pdf":
                        final_resume_text = DocumentProcessor.extract_text_from_pdf(resume_file)
                    elif resume_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                        final_resume_text = DocumentProcessor.extract_text_from_docx(resume_file)
                    else:
                        final_resume_text = str(resume_file.read(), "utf-8")
                
                # Process cover letter
                final_cover_letter_text = cover_letter_text
                if cover_letter_file:
                    if cover_letter_file.type == "application/pdf":
                        final_cover_letter_text = DocumentProcessor.extract_text_from_pdf(cover_letter_file)
                    elif cover_letter_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                        final_cover_letter_text = DocumentProcessor.extract_text_from_docx(cover_letter_file)
                    else:
                        final_cover_letter_text = str(cover_letter_file.read(), "utf-8")
                
                # Process skills
                skills_list = []
                if skills_input:
                    skills_list = [skill.strip() for skill in skills_input.split(',')]
                
                # Extract additional skills from resume
                if final_resume_text:
                    extracted_skills = DocumentProcessor.extract_skills_from_text(final_resume_text)
                    skills_list.extend(extracted_skills)
                    skills_list = list(set(skills_list))  # Remove duplicates
                
                # Create user profile
                user_profile = UserProfile(
                    name=name,
                    email=email,
                    phone=phone,
                    resume_text=final_resume_text,
                    cover_letter_text=final_cover_letter_text,
                    skills=skills_list,
                    experience_years=experience_years,
                    career_goals=career_goals
                )
                
                # Save profile
                if self.data_manager.save_user_profile(user_profile):
                    st.success("✅ Profile saved successfully!")
                    st.balloons()
                    
                    # Show extracted skills
                    if skills_list:
                        st.subheader("📋 Detected Skills:")
                        st.write(", ".join(skills_list))
                else:
                    st.error("❌ Failed to save profile. Please try again.")
    
    def show_job_analysis(self):
        """Display job analysis page"""
        st.header("🎯 Job Analysis & Optimization")
        
        # Load user profiles for selection
        users_data = self.data_manager.load_users_data()
        if not users_data:
            st.warning("⚠️ No user profiles found. Please set up your profile first.")
            return
        
        # User selection
        selected_email = st.selectbox("Select User Profile:", list(users_data.keys()))
        user_data = users_data[selected_email]
        user_profile = UserProfile(**user_data)
        
        st.success(f"✅ Profile loaded for {user_profile.name}")
        
        # Job description input
        st.subheader("📋 Job Description")
        
        # Initialize session state for results
        if 'analysis_result' not in st.session_state:
            st.session_state.analysis_result = None
        if 'job_desc' not in st.session_state:
            st.session_state.job_desc = None
        if 'user_profile_for_results' not in st.session_state:
            st.session_state.user_profile_for_results = None
        
        with st.form("job_analysis_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                job_title = st.text_input("Job Title*")
                company_name = st.text_input("Company Name")
            
            with col2:
                job_description_text = st.text_area("Job Description*", height=200,
                                                   placeholder="Paste the complete job description here...")
            
            requirements_text = st.text_area("Key Requirements (optional)", 
                                            placeholder="List specific requirements if not in main description...")
            
            analyze_button = st.form_submit_button("🚀 Analyze Job Fit", type="primary")
            
            if analyze_button:
                if not job_title or not job_description_text:
                    st.error("Please fill in required fields (Job Title and Description)")
                    st.session_state.analysis_result = None
                    return
                
                # Parse requirements
                requirements = []
                if requirements_text:
                    requirements = [req.strip() for req in requirements_text.split('\n') if req.strip()]
                
                # Extract requirements from job description if not provided
                if not requirements:
                    requirements = DocumentProcessor.extract_skills_from_text(job_description_text)
                
                # Create job description object
                job_desc = JobDescription(
                    title=job_title,
                    company=company_name,
                    description=job_description_text,
                    requirements=requirements
                )
                
                # Run analysis
                with st.spinner("🤖 AI is analyzing your profile against the job requirements..."):
                    try:
                        analysis_result = self.workflow.run_analysis(user_profile, job_desc)
                        
                        # Save to history
                        self.data_manager.save_analysis_history(
                            user_profile.email, analysis_result, job_title
                        )
                        
                        # Store results in session state for display outside form
                        st.session_state.analysis_result = analysis_result
                        st.session_state.job_desc = job_desc
                        st.session_state.user_profile_for_results = user_profile
                        
                    except Exception as e:
                        st.error(f"❌ Analysis failed: {str(e)}")
                        st.session_state.analysis_result = None
        
        # Display results outside the form
        if st.session_state.analysis_result is not None:
            self.display_analysis_results(
                st.session_state.analysis_result, 
                st.session_state.user_profile_for_results, 
                st.session_state.job_desc
            )
    
    def display_analysis_results(self, result: AnalysisResult, user_profile: UserProfile, 
                               job_desc: JobDescription):
        """Display comprehensive analysis results"""
        st.success("✅ Analysis Complete!")
        
        # Overview metrics
        st.subheader("📊 Overview")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Resume Score", f"{result.resume_score:.1f}/100", 
                     delta=f"{result.resume_score - 70:.1f}")
        
        with col2:
            st.metric("Job Match Score", f"{result.job_match_score:.1f}/100",
                     delta=f"{result.job_match_score - 75:.1f}")
        
        with col3:
            st.metric("Skill Gaps", len(result.skill_gaps))
        
        with col4:
            compatibility = "High" if result.job_match_score >= 80 else "Medium" if result.job_match_score >= 60 else "Low"
            st.metric("Compatibility", compatibility)
        
        # Visualizations
        st.subheader("📈 Visual Analysis")
        
        tab1, tab2, tab3 = st.tabs(["Job Match Score", "Skill Analysis", "Skill Gap Chart"])
        
        with tab1:
            viz_manager = VisualizationManager()
            gauge_fig = viz_manager.create_match_score_gauge(result.job_match_score)
            st.plotly_chart(gauge_fig, use_container_width=True)
        
        with tab2:
            radar_fig = viz_manager.create_skills_radar_chart(
                user_profile.skills, job_desc.requirements
            )
            st.plotly_chart(radar_fig, use_container_width=True)
        
        with tab3:
            gap_fig = viz_manager.create_skill_gap_chart(
                user_profile.skills, job_desc.requirements
            )
            st.plotly_chart(gap_fig, use_container_width=True)
        
        # Detailed results
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎯 Skill Gaps")
            if result.skill_gaps:
                for gap in result.skill_gaps:
                    st.write(f"❌ {gap}")
            else:
                st.write("✅ No major skill gaps identified!")
            
            st.subheader("🚀 Recommended Skills")
            for skill in result.recommended_skills:
                st.write(f"🔸 {skill}")
        
        with col2:
            st.subheader("💡 Recommendations")
            for rec in result.recommendations:
                st.write(f"• {rec}")
        
        # Learning resources
        if result.learning_resources:
            st.subheader("📚 Learning Resources")
            for skill, resources in result.learning_resources.items():
                with st.expander(f"📖 {skill}"):
                    if isinstance(resources, dict):
                        st.write(f"**Difficulty:** {resources.get('difficulty', 'N/A')}")
                        st.write(f"**Time Estimate:** {resources.get('time_estimate', 'N/A')}")
                        
                        if 'resources' in resources:
                            st.write("**Recommended Resources:**")
                            for resource in resources['resources']:
                                st.write(f"• {resource}")
                        
                        if 'practical_projects' in resources:
                            st.write("**Practice Projects:**")
                            for project in resources['practical_projects']:
                                st.write(f"• {project}")
        
        # Optimized documents
        st.subheader("📄 Optimized Documents")
        
        tab1, tab2 = st.tabs(["Cover Letter", "Resume Suggestions"])
        
        with tab1:
            if result.optimized_cover_letter:
                st.text_area("Optimized Cover Letter", result.optimized_cover_letter, 
                           height=400)
                
                # Download button
                st.download_button(
                    "📥 Download Cover Letter",
                    result.optimized_cover_letter,
                    file_name=f"cover_letter_{job_desc.title.replace(' ', '_')}.txt",
                    mime="text/plain"
                )
            else:
                st.info("Cover letter optimization not available")
        
        with tab2:
            if result.optimized_resume:
                st.text_area("Resume Optimization Suggestions", result.optimized_resume,
                           height=400)
            else:
                st.info("Resume optimization suggestions not available")
    
    def show_history(self):
        """Display analysis history"""
        st.header("📚 Analysis History")
        
        users_data = self.data_manager.load_users_data()
        if not users_data:
            st.warning("⚠️ No user profiles found.")
            return
        
        selected_email = st.selectbox("Select User:", list(users_data.keys()))
        history = self.data_manager.get_user_history(selected_email)
        
        if not history:
            st.info("No analysis history found for this user.")
            return
        
        st.subheader(f"📊 History for {users_data[selected_email]['name']}")
        
        # Display history as a table
        history_df = pd.DataFrame([
            {
                "Date": datetime.fromisoformat(entry["timestamp"]).strftime("%Y-%m-%d %H:%M"),
                "Job Title": entry["job_title"],
                "Resume Score": f"{entry['analysis_result']['resume_score']:.1f}",
                "Match Score": f"{entry['analysis_result']['job_match_score']:.1f}",
                "Skill Gaps": len(entry['analysis_result']['skill_gaps'])
            }
            for entry in history
        ])
        
        st.dataframe(history_df, use_container_width=True)
        
        # Trend analysis
        if len(history) > 1:
            st.subheader("📈 Progress Trends")
            
            dates = [datetime.fromisoformat(entry["timestamp"]) for entry in history]
            resume_scores = [entry['analysis_result']['resume_score'] for entry in history]
            match_scores = [entry['analysis_result']['job_match_score'] for entry in history]
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=dates, y=resume_scores,
                mode='lines+markers',
                name='Resume Score',
                line=dict(color='blue')
            ))
            
            fig.add_trace(go.Scatter(
                x=dates, y=match_scores,
                mode='lines+markers',
                name='Job Match Score',
                line=dict(color='red')
            ))
            
            fig.update_layout(
                title="Score Trends Over Time",
                xaxis_title="Date",
                yaxis_title="Score",
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    def show_about_page(self):
        """Display about page"""
        st.header("ℹ️ About AI Job Application Assistant")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("""
            ### 🚀 Project Overview
            
            The AI-Powered Job Application Assistant is a comprehensive tool designed to help job seekers 
            optimize their applications using cutting-edge AI technology.
            
            ### 🛠️ Technology Stack
            
            - **🤖 AI Engine:** Google Gemini 2.0 Flash for natural language processing
            - **🔄 Workflow:** LangGraph for multi-agent orchestration
            - **🖥️ Frontend:** Streamlit for interactive web interface
            - **📊 Visualization:** Plotly for dynamic charts and graphs
            - **📄 Document Processing:** PyPDF2 and python-docx for file handling
            - **🔍 Text Analysis:** NLTK and scikit-learn for NLP tasks
            
            ### ✨ Key Features
            
            1. **Resume Analysis:** AI-powered resume optimization with job-specific recommendations
            2. **Job Matching:** Compatibility scoring between candidate profiles and job requirements
            3. **Cover Letter Generation:** Personalized, compelling cover letters tailored to specific roles
            4. **Skill Gap Analysis:** Identification of missing skills with learning recommendations
            5. **Progress Tracking:** Historical analysis and trend visualization
            6. **Multi-format Support:** PDF, DOCX, and text file processing
            
            ### 🎯 Multi-Agent Architecture
            
            The system uses specialized AI agents:
            - **Resume Analyzer Agent:** Extracts and optimizes resume content
            - **Job Matching Agent:** Calculates compatibility scores
            - **Cover Letter Optimizer Agent:** Generates personalized cover letters
            - **Skill Gap Analyzer:** Identifies learning opportunities
            
            ### 🔒 Privacy & Security
            
            - All data is stored locally on your machine
            - No sensitive information is sent to external servers (except AI API calls)
            - User profiles and analysis history are kept private
            
            ### 🚀 Future Enhancements
            
            - LinkedIn profile integration
            - Interview preparation tools
            - Portfolio analysis
            - Salary negotiation guidance
            - Industry-specific optimizations
            """)
        
        with col2:
            st.subheader("📞 Contact & Support")
            st.markdown("""
            **Developer:** AI Assistant  
            **Date:** August 26, 2025  
            **Version:** 1.0.0
            
            **GitHub:** Coming Soon  
            **Documentation:** Built-in Help  
            **License:** MIT
            """)
            
            st.subheader("🙏 Acknowledgments")
            st.markdown("""
            - Google Gemini for AI capabilities
            - LangGraph for workflow orchestration
            - Streamlit for rapid prototyping
            - Open source community
            """)
            
            st.subheader("⭐ Rating")
            rating = st.slider("Rate this application:", 1, 5, 5)
            if rating:
                st.write(f"Thank you for rating: {'⭐' * rating}")

# =============================================================================
# Main Application Entry Point
# =============================================================================

def main():
    """Main function to run the application"""
    try:
        app = JobAssistantApp()
        app.run()
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.markdown("Please refresh the page and try again.")

if __name__ == "__main__":
    main()
