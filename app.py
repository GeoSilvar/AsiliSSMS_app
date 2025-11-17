import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import hashlib
import sqlite3
import os
from config import Config
from services.auth import AuthenticationService
from services.students import StudentService
from services.assessments import AssessmentService
from services.payments import PaymentService
from services.analytics import AnalyticsService

# Page configuration
st.set_page_config(
    page_title="Asili SSMS",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
def load_css():
    st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #1e40af;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sdg-card {
        background: linear-gradient(135deg, #1e40af 0%, #059669 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .metric-card {
        background-color: #f8fafc;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #1e40af;
        margin: 0.5rem 0;
    }
    .success-card {
        border-left-color: #059669;
    }
    .warning-card {
        border-left-color: #d97706;
    }
    </style>
    """, unsafe_allow_html=True)

class AsiliSSMSApp:
    def __init__(self):
        self.config = Config()
        self.auth = AuthenticationService()
        self.students = StudentService()
        self.assessments = AssessmentService()
        self.payments = PaymentService()
        self.analytics = AnalyticsService()
        load_css()
        
    def run(self):
        # Initialize session state
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        if 'user_role' not in st.session_state:
            st.session_state.user_role = None
        if 'user_id' not in st.session_state:
            st.session_state.user_id = None
            
        if not st.session_state.authenticated:
            self.show_login_page()
        else:
            self.show_main_app()
    
    def show_login_page(self):
        st.markdown('<h1 class="main-header">Asili SSMS</h1>', unsafe_allow_html=True)
        st.markdown('<div style="text-align: center; color: #64748b; margin-bottom: 3rem;">Smart School Management System - Aligned with UN SDG 4</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            with st.container():
                st.subheader("🎓 Welcome Back")
                
                tab1, tab2 = st.tabs(["Login", "Register"])
                
                with tab1:
                    with st.form("login_form"):
                        email = st.text_input("📧 Email Address")
                        password = st.text_input("🔒 Password", type="password")
                        role = st.selectbox("👤 Role", ["admin", "teacher", "student", "parent"])
                        
                        if st.form_submit_button("Sign In", use_container_width=True):
                            user = self.auth.authenticate_user(email, password, role)
                            if user:
                                st.session_state.authenticated = True
                                st.session_state.user_role = role
                                st.session_state.user_id = user['id']
                                st.session_state.user_name = user['name']
                                st.rerun()
                            else:
                                st.error("Invalid credentials or role mismatch")
                
                with tab2:
                    with st.form("register_form"):
                        col1, col2 = st.columns(2)
                        with col1:
                            first_name = st.text_input("First Name")
                            email = st.text_input("Email")
                            role = st.selectbox("Role", ["admin", "teacher", "student", "parent"])
                        with col2:
                            last_name = st.text_input("Last Name")
                            password = st.text_input("Password", type="password")
                            phone = st.text_input("Phone Number")
                        
                        if st.form_submit_button("Create Account", use_container_width=True):
                            if self.auth.register_user(first_name, last_name, email, password, role, phone):
                                st.success("Account created successfully! Please login.")
                            else:
                                st.error("Registration failed. Email might already exist.")
                
            # SDG 4 Information
            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown('<div class="sdg-card">', unsafe_allow_html=True)
                st.markdown("### 🎯 UN SDG 4")
                st.markdown("**Quality Education**")
                st.markdown("Ensure inclusive and equitable quality education and promote lifelong learning opportunities for all")
                st.markdown('</div>', unsafe_allow_html=True)
            
            with col2:
                st.markdown("### 🇰🇪 CBC Aligned")
                st.markdown("""
                - Competency-Based Curriculum
                - Kenya Data Protection Compliant
                - M-Pesa Integration
                - Offline Capable
                """)
    
    def show_main_app(self):
        # Sidebar
        with st.sidebar:
            st.markdown(f"### 👋 Welcome, {st.session_state.user_name}")
            st.markdown(f"**Role:** {st.session_state.user_role.title()}")
            st.markdown("---")
            
            # Navigation based on role
            if st.session_state.user_role == "admin":
                menu_options = ["Dashboard", "Student Management", "Teacher Management", 
                              "Finance", "Analytics", "System Settings"]
            elif st.session_state.user_role == "teacher":
                menu_options = ["Dashboard", "My Classes", "Assessments", "Attendance", "Reports"]
            elif st.session_state.user_role == "student":
                menu_options = ["Dashboard", "My Performance", "Attendance", "Fees"]
            else:  # parent
                menu_options = ["Dashboard", "Children", "Performance", "Payments"]
            
            selected_menu = st.radio("Navigation", menu_options)
            
            st.markdown("---")
            if st.button("🚪 Logout"):
                st.session_state.authenticated = False
                st.session_state.user_role = None
                st.session_state.user_id = None
                st.rerun()
        
        # Main content area
        if selected_menu == "Dashboard":
            self.show_dashboard()
        elif selected_menu == "Student Management":
            self.show_student_management()
        elif selected_menu == "Assessments":
            self.show_assessments()
        elif selected_menu == "Finance":
            self.show_finance()
        elif selected_menu == "Analytics":
            self.show_analytics()
        elif selected_menu == "My Performance":
            self.show_student_performance()
        elif selected_menu == "Children":
            self.show_parent_dashboard()
    
    def show_dashboard(self):
        st.title("📊 Dashboard")
        
        # Role-based dashboard
        if st.session_state.user_role == "admin":
            self.show_admin_dashboard()
        elif st.session_state.user_role == "teacher":
            self.show_teacher_dashboard()
        elif st.session_state.user_role == "student":
            self.show_student_dashboard()
        else:
            self.show_parent_dashboard()
    
    def show_admin_dashboard(self):
        # Quick stats
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Total Students", "1,247", "12%")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="metric-card success-card">', unsafe_allow_html=True)
            st.metric("Teaching Staff", "48", "3%")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="metric-card warning-card">', unsafe_allow_html=True)
            st.metric("Attendance Rate", "94%", "-2%")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col4:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Fee Collection", "87%", "5%")
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Enrollment by grade
            enrollment_data = {
                'Grade': ['PP1', 'PP2', 'Grade 1', 'Grade 2', 'Grade 3', 'Grade 4'],
                'Students': [120, 115, 210, 205, 198, 195]
            }
            df_enrollment = pd.DataFrame(enrollment_data)
            fig = px.bar(df_enrollment, x='Grade', y='Students', 
                        title="Student Enrollment by Grade",
                        color='Students')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Performance distribution
            performance_data = {
                'Level': ['Emerging', 'Developing', 'Proficient', 'Advanced'],
                'Count': [45, 120, 350, 180]
            }
            df_performance = pd.DataFrame(performance_data)
            fig = px.pie(df_performance, values='Count', names='Level',
                        title="Competency Level Distribution")
            st.plotly_chart(fig, use_container_width=True)
        
        # Recent activities
        st.subheader("Recent Activities")
        activities = [
            {"time": "2 mins ago", "activity": "New student registered - Jane Mwangi"},
            {"time": "1 hour ago", "activity": "Fee payment received - KES 5,000"},
            {"time": "3 hours ago", "activity": "Assessment completed - Mathematics Grade 4"},
            {"time": "5 hours ago", "activity": "Teacher CPD session recorded"},
        ]
        
        for activity in activities:
            st.write(f"🕒 **{activity['time']}**: {activity['activity']}")
    
    def show_student_management(self):
        st.title("👥 Student Management")
        
        tab1, tab2, tab3, tab4 = st.tabs(["All Students", "Add Student", "Attendance", "Special Needs"])
        
        with tab1:
            # Student list with filters
            col1, col2, col3 = st.columns(3)
            with col1:
                grade_filter = st.selectbox("Filter by Grade", ["All", "PP1", "PP2", "Grade 1", "Grade 2", "Grade 3", "Grade 4"])
            with col2:
                stream_filter = st.selectbox("Filter by Stream", ["All", "Blue", "Green", "Red", "Yellow"])
            with col3:
                search_query = st.text_input("Search Students")
            
            # Sample student data
            students_data = {
                'Admission No': ['SCH001', 'SCH002', 'SCH003', 'SCH004'],
                'Name': ['John Kamau', 'Mary Wanjiku', 'Peter Omondi', 'Grace Achieng'],
                'Grade': ['Grade 4', 'Grade 3', 'Grade 4', 'Grade 2'],
                'Stream': ['Blue', 'Green', 'Blue', 'Yellow'],
                'Gender': ['Male', 'Female', 'Male', 'Female'],
                'Attendance': ['95%', '88%', '92%', '96%']
            }
            df = pd.DataFrame(students_data)
            st.dataframe(df, use_container_width=True)
        
        with tab2:
            with st.form("add_student_form"):
                col1, col2 = st.columns(2)
                with col1:
                    first_name = st.text_input("First Name")
                    date_of_birth = st.date_input("Date of Birth")
                    grade = st.selectbox("Grade", ["PP1", "PP2", "Grade 1", "Grade 2", "Grade 3", "Grade 4"])
                    special_needs = st.selectbox("Special Needs", ["None", "Physical", "Learning", "Visual", "Hearing"])
                
                with col2:
                    last_name = st.text_input("Last Name")
                    gender = st.selectbox("Gender", ["Male", "Female", "Other"])
                    stream = st.selectbox("Stream", ["Blue", "Green", "Red", "Yellow"])
                    emergency_contact = st.text_input("Emergency Contact")
                
                if st.form_submit_button("Add Student", use_container_width=True):
                    st.success(f"Student {first_name} {last_name} added successfully!")
    
    def show_assessments(self):
        st.title("📝 CBC Assessments")
        
        tab1, tab2, tab3 = st.tabs(["Record Assessment", "View Assessments", "Competency Progress"])
        
        with tab1:
            with st.form("assessment_form"):
                col1, col2 = st.columns(2)
                with col1:
                    student = st.selectbox("Student", ["John Kamau", "Mary Wanjiku", "Peter Omondi"])
                    subject = st.selectbox("Subject", ["Mathematics", "English", "Kiswahili", "Science", "Social Studies"])
                    competency_domain = st.selectbox("Competency Domain", ["Numeracy", "Literacy", "Communication", "Problem Solving"])
                
                with col2:
                    competency_level = st.select_slider("Competency Level", 
                                                       options=["Emerging", "Developing", "Proficient", "Advanced"])
                    score = st.number_input("Score", min_value=0, max_value=100, value=75)
                    assessment_date = st.date_input("Assessment Date")
                
                comments = st.text_area("Teacher Comments")
                cbc_strands = st.multiselect("CBC Strands", [
                    "Number Concepts", "Measurement", "Geometry", "Reading", "Writing",
                    "Listening", "Speaking", "Scientific Investigation", "Environmental Care"
                ])
                
                if st.form_submit_button("Save Assessment", use_container_width=True):
                    st.success("Assessment recorded successfully!")
        
        with tab2:
            # Assessment history
            assessments_data = {
                'Date': ['2024-01-15', '2024-01-10', '2024-01-05'],
                'Student': ['John Kamau', 'Mary Wanjiku', 'Peter Omondi'],
                'Subject': ['Mathematics', 'English', 'Science'],
                'Competency': ['Proficient', 'Advanced', 'Developing'],
                'Score': [85, 92, 68],
                'Teacher': ['Mr. Maina', 'Ms. Atieno', 'Mr. Odhiambo']
            }
            df = pd.DataFrame(assessments_data)
            st.dataframe(df, use_container_width=True)
        
        with tab3:
            # Competency progress chart
            progress_data = {
                'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                'Numeracy': [65, 68, 72, 75, 78, 82],
                'Literacy': [70, 72, 75, 77, 80, 83],
                'Science': [60, 65, 68, 72, 75, 78]
            }
            df_progress = pd.DataFrame(progress_data)
            fig = px.line(df_progress, x='Month', y=['Numeracy', 'Literacy', 'Science'],
                         title="Average Competency Progress")
            st.plotly_chart(fig, use_container_width=True)
    
    def show_finance(self):
        st.title("💰 Finance Management")
        
        tab1, tab2, tab3 = st.tabs(["Fee Structure", "Payments", "Reports"])
        
        with tab1:
            st.subheader("Term Fee Structure")
            fee_data = {
                'Grade': ['PP1', 'PP2', 'Grade 1', 'Grade 2', 'Grade 3', 'Grade 4'],
                'Term 1': [5000, 5000, 6000, 6000, 7000, 7000],
                'Term 2': [4500, 4500, 5500, 5500, 6500, 6500],
                'Term 3': [4000, 4000, 5000, 5000, 6000, 6000]
            }
            df_fees = pd.DataFrame(fee_data)
            st.dataframe(df_fees, use_container_width=True)
        
        with tab2:
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("M-Pesa Payment")
                with st.form("mpesa_payment"):
                    student = st.selectbox("Select Student", ["John Kamau", "Mary Wanjiku"])
                    amount = st.number_input("Amount (KES)", min_value=100, value=5000)
                    phone = st.text_input("M-Pesa Phone Number", value="2547")
                    description = st.text_input("Payment Description", value="Term 1 Fees 2024")
                    
                    if st.form_submit_button("💸 Initiate M-Pesa Payment", use_container_width=True):
                        st.success("Payment initiated! Check your phone to complete the transaction.")
            
            with col2:
                st.subheader("Recent Payments")
                payments_data = {
                    'Date': ['2024-01-15', '2024-01-10', '2024-01-08'],
                    'Student': ['John Kamau', 'Mary Wanjiku', 'Peter Omondi'],
                    'Amount': [5000, 5000, 6000],
                    'Method': ['M-Pesa', 'M-Pesa', 'Cash'],
                    'Status': ['Completed', 'Completed', 'Pending']
                }
                df_payments = pd.DataFrame(payments_data)
                st.dataframe(df_payments, use_container_width=True)
    
    def show_analytics(self):
        st.title("📈 SDG 4 Analytics")
        
        # SDG 4 Metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Enrollment Rate", "95%", "2%")
        with col2:
            st.metric("Gender Parity", "98%", "1%")
        with col3:
            st.metric("Completion Rate", "89%", "3%")
        with col4:
            st.metric("Literacy Rate", "76%", "4%")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Enrollment trends
            enrollment_trends = {
                'Year': [2020, 2021, 2022, 2023, 2024],
                'Boys': [450, 480, 520, 580, 620],
                'Girls': [420, 460, 500, 560, 600]
            }
            df_trends = pd.DataFrame(enrollment_trends)
            fig = px.line(df_trends, x='Year', y=['Boys', 'Girls'], 
                         title="Enrollment Trends - Gender Parity")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Competency achievement
            competency_data = {
                'Subject': ['Math', 'English', 'Science', 'SST'],
                'Boys': [72, 68, 75, 70],
                'Girls': [75, 82, 78, 74]
            }
            df_competency = pd.DataFrame(competency_data)
            fig = px.bar(df_competency, x='Subject', y=['Boys', 'Girls'],
                        title="Average Competency by Subject and Gender",
                        barmode='group')
            st.plotly_chart(fig, use_container_width=True)
        
        # School performance comparison
        st.subheader("School Performance Indicators")
        performance_indicators = {
            'Indicator': ['Enrollment Rate', 'Attendance', 'Completion', 'Literacy', 'Numeracy'],
            'Our School': [95, 94, 89, 76, 74],
            'County Avg': [88, 85, 82, 68, 65],
            'National Avg': [85, 82, 80, 65, 62]
        }
        df_performance = pd.DataFrame(performance_indicators)
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=df_performance['Our School'],
            theta=df_performance['Indicator'],
            fill='toself',
            name='Our School'
        ))
        fig.add_trace(go.Scatterpolar(
            r=df_performance['County Avg'],
            theta=df_performance['Indicator'],
            fill='toself',
            name='County Average'
        ))
        fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                         showlegend=True)
        st.plotly_chart(fig, use_container_width=True)
    
    def show_student_performance(self):
        st.title("🎯 My Performance")
        
        # Student performance overview
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Overall Average", "82%", "3%")
        with col2:
            st.metric("Attendance", "95%", "1%")
        with col3:
            st.metric("Rank in Class", "5/45", "2")
        
        # Subject performance
        subjects_data = {
            'Subject': ['Mathematics', 'English', 'Kiswahili', 'Science', 'Social Studies'],
            'Score': [85, 78, 82, 88, 75],
            'Competency': ['Proficient', 'Developing', 'Proficient', 'Advanced', 'Developing']
        }
        df_subjects = pd.DataFrame(subjects_data)
        
        fig = px.bar(df_subjects, x='Subject', y='Score', color='Competency',
                    title="Subject Performance")
        st.plotly_chart(fig, use_container_width=True)
    
    def show_parent_dashboard(self):
        st.title("👨‍👩‍👧‍👦 Parent Dashboard")
        
        # Children overview
        st.subheader("My Children")
        children_data = {
            'Name': ['John Kamau Jr.', 'Mary Kamau'],
            'Grade': ['Grade 4', 'Grade 2'],
            'Attendance': ['96%', '94%'],
            'Performance': ['Excellent', 'Good'],
            'Fee Balance': ['Paid', 'KES 2,000']
        }
        df_children = pd.DataFrame(children_data)
        st.dataframe(df_children, use_container_width=True)
        
        # Performance alerts
        st.subheader("Recent Updates")
        updates = [
            "📚 John completed Mathematics assessment - Score: 85%",
            "✅ Mary's attendance this week: 100%",
            "💰 Fee reminder: Term 1 balance due in 2 weeks",
            "🏆 John improved to 3rd position in class"
        ]
        
        for update in updates:
            st.info(update)

if __name__ == "__main__":
    app = AsiliSSMSApp()
    app.run()