"""
AI-Powered Job Application Assistant - Minimal Version
=====================================================

A simplified version that avoids problematic imports and focuses on core functionality.
"""

import os
import json
import re
import tempfile
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path

# Core libraries that should work
try:
    import streamlit as st
    STREAMLIT_AVAILABLE = True
except ImportError:
    STREAMLIT_AVAILABLE = False
    print("Streamlit not available. Please install with: pip install streamlit")

try:
    import pandas as pd
    import numpy as np
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    print("Pandas not available. Please install with: pip install pandas numpy")

try:
    import plotly.graph_objects as go
    import plotly.express as px
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    print("Plotly not available. Please install with: pip install plotly")

# Document processing
try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

# AI library
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("Google Generative AI not available. Please install with: pip install google-generativeai")

# Text processing
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

# =============================================================================
# Data Models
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
        if not PDF_AVAILABLE:
            if STREAMLIT_AVAILABLE:
                st.error("PDF processing not available. Please install PyPDF2")
            return ""
        try:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            if STREAMLIT_AVAILABLE:
                st.error(f"Error reading PDF: {str(e)}")
            return ""
    
    @staticmethod
    def extract_text_from_docx(file) -> str:
        """Extract text from DOCX file"""
        if not DOCX_AVAILABLE:
            if STREAMLIT_AVAILABLE:
                st.error("DOCX processing not available. Please install python-docx")
            return ""
        try:
            doc = Document(file)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            if STREAMLIT_AVAILABLE:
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
        if not SKLEARN_AVAILABLE:
            # Fallback to simple word overlap
            words1 = set(text1.lower().split())
            words2 = set(text2.lower().split())
            intersection = len(words1.intersection(words2))
            union = len(words1.union(words2))
            return intersection / union if union > 0 else 0.0
        
        try:
            vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
            tfidf_matrix = vectorizer.fit_transform([text1, text2])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return float(similarity)
        except:
            return 0.0

# =============================================================================
# AI Agents
# =============================================================================

class GeminiAgent:
    """Base agent using Gemini 2.0 Flash"""
    
    def __init__(self, api_key: str):
        if not GEMINI_AVAILABLE:
            raise ImportError("Google Generative AI not available. Please install: pip install google-generativeai")
        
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

# =============================================================================
# Simplified Workflow
# =============================================================================

class JobApplicationWorkflow:
    """Simplified workflow for job application optimization"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.resume_analyzer = ResumeAnalyzerAgent(api_key)
        self.job_matcher = JobMatchingAgent(api_key)
        self.cover_letter_optimizer = CoverLetterOptimizerAgent(api_key)
    
    def run_analysis(self, user_profile: UserProfile, job_description: JobDescription) -> AnalysisResult:
        """Run the complete analysis workflow"""
        try:
            # Initialize result
            result = AnalysisResult()
            
            if STREAMLIT_AVAILABLE:
                # Step 1: Analyze resume
                st.info("🔍 Analyzing resume...")
                
            resume_analysis = self.resume_analyzer.analyze_resume(
                user_profile.resume_text,
                job_description.description
            )
            
            if resume_analysis:
                result.resume_score = resume_analysis.get('overall_score', 0)
                result.recommendations.extend(resume_analysis.get('suggestions', []))
            
            if STREAMLIT_AVAILABLE:
                # Step 2: Analyze job match
                st.info("🎯 Calculating job match...")
                
            job_match_analysis = self.job_matcher.calculate_job_match(
                user_profile,
                job_description
            )
            
            if job_match_analysis:
                result.job_match_score = job_match_analysis.get('match_score', 0)
                result.recommendations.extend(job_match_analysis.get('recommendations', []))
            
            if STREAMLIT_AVAILABLE:
                # Step 3: Optimize cover letter
                st.info("✍️ Generating cover letter...")
                
            cover_letter = self.cover_letter_optimizer.optimize_cover_letter(
                user_profile,
                job_description,
                user_profile.cover_letter_text
            )
            
            if cover_letter:
                result.optimized_cover_letter = cover_letter
            
            # Simple skill gap analysis
            if STREAMLIT_AVAILABLE:
                st.info("📊 Analyzing skill gaps...")
                
            user_skills_lower = [skill.lower() for skill in user_profile.skills]
            required_skills_lower = [skill.lower() for skill in job_description.requirements]
            
            skill_gaps = []
            for req_skill in job_description.requirements:
                if req_skill.lower() not in user_skills_lower:
                    skill_gaps.append(req_skill)
            
            result.skill_gaps = skill_gaps
            result.recommended_skills = skill_gaps[:5]  # Top 5 missing skills
            
            return result
            
        except Exception as e:
            if STREAMLIT_AVAILABLE:
                st.error(f"Analysis failed: {str(e)}")
            else:
                print(f"Analysis failed: {str(e)}")
            return AnalysisResult()

# =============================================================================
# Data Storage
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
            if STREAMLIT_AVAILABLE:
                st.error(f"Error saving user profile: {str(e)}")
            else:
                print(f"Error saving user profile: {str(e)}")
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
            if STREAMLIT_AVAILABLE:
                st.error(f"Error saving analysis history: {str(e)}")
            else:
                print(f"Error saving analysis history: {str(e)}")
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
# Streamlit Web Interface (if available)
# =============================================================================

def create_simple_app():
    """Create a simple command-line version if Streamlit is not available"""
    print("🤖 AI-Powered Job Application Assistant")
    print("=" * 50)
    
    if not GEMINI_AVAILABLE:
        print("❌ Google Generative AI is required but not installed.")
        print("Please install with: pip install google-generativeai")
        return
    
    api_key = input("Enter your Gemini API key: ")
    
    try:
        workflow = JobApplicationWorkflow(api_key)
        print("✅ API key configured successfully!")
        
        # Simple workflow
        print("\n📋 Profile Setup")
        name = input("Your name: ")
        email = input("Your email: ")
        experience = int(input("Years of experience: ") or "0")
        resume_text = input("Paste your resume text (or press Enter to skip): ")
        skills_input = input("List your skills (comma-separated): ")
        
        skills = [skill.strip() for skill in skills_input.split(',')] if skills_input else []
        
        user_profile = UserProfile(
            name=name,
            email=email,
            resume_text=resume_text,
            skills=skills,
            experience_years=experience
        )
        
        print("\n🎯 Job Analysis")
        job_title = input("Job title: ")
        company = input("Company name: ")
        job_desc_text = input("Paste job description: ")
        
        job_desc = JobDescription(
            title=job_title,
            company=company,
            description=job_desc_text
        )
        
        print("\n🤖 Running AI Analysis...")
        result = workflow.run_analysis(user_profile, job_desc)
        
        print("\n📊 Results:")
        print(f"Resume Score: {result.resume_score:.1f}/100")
        print(f"Job Match Score: {result.job_match_score:.1f}/100")
        print(f"Skill Gaps: {', '.join(result.skill_gaps) if result.skill_gaps else 'None identified'}")
        
        if result.optimized_cover_letter:
            print(f"\n✍️ Optimized Cover Letter:\n{result.optimized_cover_letter}")
        
        print("\n💡 Recommendations:")
        for rec in result.recommendations:
            print(f"• {rec}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")

class JobAssistantApp:
    """Main Streamlit application"""
    
    def __init__(self):
        if not STREAMLIT_AVAILABLE:
            print("Streamlit not available. Using command-line interface.")
            create_simple_app()
            return
            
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
        if not STREAMLIT_AVAILABLE:
            return
            
        st.title("🤖 AI-Powered Job Application Assistant")
        st.markdown("---")
        
        # Check for missing dependencies
        missing_deps = []
        if not GEMINI_AVAILABLE:
            missing_deps.append("google-generativeai")
        if not PANDAS_AVAILABLE:
            missing_deps.append("pandas numpy")
        if not PLOTLY_AVAILABLE:
            missing_deps.append("plotly")
        
        if missing_deps:
            st.error(f"❌ Missing dependencies: {', '.join(missing_deps)}")
            st.markdown("Install with: `pip install " + " ".join(missing_deps) + "`")
            return
        
        # Sidebar for API key and navigation
        with st.sidebar:
            st.header("Configuration")
            
            # Try to get API key from Streamlit secrets first
            api_key = None
            try:
                api_key = st.secrets["general"]["GEMINI_API_KEY"]
                if api_key and api_key != "your_gemini_api_key_here":
                    st.success("✅ API Key loaded from secrets!")
                else:
                    api_key = None
            except:
                api_key = None
            
            # If no secrets, ask user to input
            if not api_key:
                api_key = st.text_input("Gemini API Key", type="password", 
                                       help="Enter your Google Gemini API key")
            
            if api_key:
                try:
                    self.workflow = JobApplicationWorkflow(api_key)
                    if not hasattr(st, 'secrets') or not st.secrets.get("general", {}).get("GEMINI_API_KEY"):
                        st.success("✅ API Key configured!")
                except Exception as e:
                    st.error(f"❌ API Key error: {str(e)}")
                    return
            else:
                st.warning("⚠️ Please enter your Gemini API key to continue")
                st.markdown("""
                To get your API key:
                1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
                2. Create a new API key
                3. Copy and paste it above
                
                **For Streamlit Cloud deployment:**
                Add your API key to the app secrets in your Streamlit Cloud dashboard.
                """)
                return
            
            st.markdown("---")
            st.header("Navigation")
            page = st.selectbox("Choose a page:", 
                              ["Home", "Profile Setup", "Job Analysis", "History"])
        
        # Main content area
        if page == "Home":
            self.show_home_page()
        elif page == "Profile Setup":
            self.show_profile_setup()
        elif page == "Job Analysis":
            self.show_job_analysis()
        elif page == "History":
            self.show_history()
    
    def show_home_page(self):
        """Display home page"""
        st.header("Welcome to Your AI Job Assistant!")
        
        st.markdown("""
        ### 🚀 Transform Your Job Search with AI
        
        Our AI-powered assistant helps you:
        - **📄 Optimize your resume** for specific job requirements
        - **✍️ Generate personalized cover letters** that stand out
        - **🎯 Analyze job compatibility** and get match scores
        - **📈 Identify skill gaps** with learning recommendations
        
        ### Get Started:
        👈 Use the sidebar to navigate to **Profile Setup** and begin!
        """)
    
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
            
            analyze_button = st.form_submit_button("🚀 Analyze Job Fit", type="primary")
            
            if analyze_button:
                if not job_title or not job_description_text:
                    st.error("Please fill in required fields (Job Title and Description)")
                    st.session_state.analysis_result = None
                    return
                
                # Extract requirements from job description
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
        """Display analysis results"""
        st.success("✅ Analysis Complete!")
        
        # Overview metrics
        st.subheader("📊 Overview")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Resume Score", f"{result.resume_score:.1f}/100")
        
        with col2:
            st.metric("Job Match Score", f"{result.job_match_score:.1f}/100")
        
        with col3:
            st.metric("Skill Gaps", len(result.skill_gaps))
        
        # Detailed results
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎯 Skill Gaps")
            if result.skill_gaps:
                for gap in result.skill_gaps:
                    st.write(f"❌ {gap}")
            else:
                st.write("✅ No major skill gaps identified!")
        
        with col2:
            st.subheader("💡 Recommendations")
            for rec in result.recommendations:
                st.write(f"• {rec}")
        
        # Optimized cover letter
        st.subheader("📄 Optimized Cover Letter")
        if result.optimized_cover_letter:
            st.text_area("Generated Cover Letter", result.optimized_cover_letter, 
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
        
        # Display history as a simple list
        for i, entry in enumerate(history):
            with st.expander(f"{entry['job_title']} - {entry['timestamp'][:10]}"):
                result = entry['analysis_result']
                st.write(f"**Resume Score:** {result['resume_score']:.1f}/100")
                st.write(f"**Job Match Score:** {result['job_match_score']:.1f}/100")
                st.write(f"**Skill Gaps:** {len(result['skill_gaps'])}")

# =============================================================================
# Main Application Entry Point
# =============================================================================

def main():
    """Main function to run the application"""
    if STREAMLIT_AVAILABLE:
        try:
            app = JobAssistantApp()
            app.run()
        except Exception as e:
            st.error(f"Application error: {str(e)}")
            st.markdown("Please refresh the page and try again.")
    else:
        create_simple_app()

if __name__ == "__main__":
    main()
