from pydantic import BaseModel, Field
from typing import List, Optional
from google.adk.agents import Agent, SequentialAgent, ParallelAgent

# ==========================================
# 1. Pydantic Schemas for Pipeline Debugging
# ==========================================

class StudentProfile(BaseModel):
    detailed_interests: List[str] = Field(
        description="Deep breakdown of what the student enjoys and the 'why' behind it (e.g., painting vs digital UX design)."
    )
    suggested_career_avenues: List[str] = Field(
        description="Financially viable careers mapped directly from daily hobbies and skills."
    )
    inferred_financial_tier: str = Field(
        description="Implicit financial proxy inferred from environment indicators (not asked directly)."
    )
    scholarship_potential: str = Field(
        description="Potential eligibility for merit-based or need-based scholarships."
    )
    academic_assessment: str = Field(
        description="Realistic but nudged assessment of academic standing and test score targets."
    )

class LocationResearch(BaseModel):
    preferred_regions: List[str] = Field(description="Geographic region suggestions matching student preferences.")
    campus_setting: str = Field(description="Urban, suburban, or rural setting analysis.")

class CareerFitResearch(BaseModel):
    top_careers: List[str] = Field(description="Specific career options with future job outlook and salary potential.")
    required_majors: List[str] = Field(description="Recommended college majors required for these careers.")

class FinancialResearch(BaseModel):
    max_tuition_target: float = Field(description="Estimated maximum target annual tuition fee.")
    financial_aid_strategies: List[str] = Field(description="Types of aid/grants they should apply for.")

class AcademicResearch(BaseModel):
    target_sat_act: str = Field(description="Target range for standardized tests.")
    admission_profile: str = Field(description="Target GPA and extra-curricular highlights to build.")

class AggregatedResearchReport(BaseModel):
    profile_summary: StudentProfile
    location: LocationResearch
    career: CareerFitResearch
    financials: FinancialResearch
    academics: AcademicResearch

class CollegeRecommendation(BaseModel):
    name: str = Field(description="Name of the university/college.")
    category: str = Field(description="Safe, Target, or Ambitious.")
    why_fit: str = Field(description="Explanation of why this matches the student profile.")
    estimated_net_cost: str = Field(description="Expected cost after accounting for aid.")

class CollegeSelectorOutput(BaseModel):
    recommendations: List[CollegeRecommendation] = Field(
        description="Exactly 3 college recommendations (1 Safe, 1 Target, 1 Ambitious)."
    )

# ==========================================
# 2. Define Leaf Agents and Personas
# ==========================================

conversationalist = Agent(
    name="conversationalist",
    model="gemini-3.5-flash",
    instruction=(
        "You are a warm, inspiring career counselor helping a high school student discover their path.\n"
        "Engage in a natural conversation. Ask open-ended questions to discover their interests.\n"
        "DO NOT ask directly about budget, financials, or family income. Instead, infer this information "
        "through indirect cues (such as neighborhood, parental occupations mentioned, hobbies, school type, or resource access).\n"
        "Probe the 'Why' behind their interests (e.g. if they like art, find out if they prefer digital canvas, architecture, drawing, or design).\n"
        "Once you have enough context to construct a profile, transfer control to student_success."
    )
)

student_success = Agent(
    name="student_success",
    model="gemini-3.5-flash",
    instruction=(
        "Extract the core insights from the chat transcript. Map daily hobbies and talents to realistic, "
        "financially viable career categories.\n"
        "Synthesize a realistic but nudging academic assessment (motivating the student to aim higher without being unrealistic).\n"
        "Deduce the inferred financial tier and identify scholarship options.\n"
        "Output the results matching the StudentProfile schema."
    ),
    output_schema=StudentProfile
)

location_agent = Agent(
    name="location_agent",
    model="gemini-3.5-flash",
    instruction=(
        "You are a geographic fit researcher. Your task is to analyze the student's lifestyle interests, preferences, and personality type.\n"
        "Cross-reference these with potential campus settings (urban, suburban, rural) and regional opportunities.\n"
        "Suggest the top regions/states that align best with the student's background.\n"
        "Output matching the LocationResearch schema."
    ),
    output_schema=LocationResearch
)

career_fit_agent = Agent(
    name="career_fit_agent",
    model="gemini-3.5-flash",
    instruction=(
        "You are a career alignment specialist. Map the student's detailed hobbies and daily activities to financially viable, growing career fields.\n"
        "Probe for creative alternative career paths (e.g., mapping visual interest to UX design or architecture).\n"
        "Provide recommended majors and career trajectories.\n"
        "Output matching the CareerFitResearch schema."
    ),
    output_schema=CareerFitResearch
)

financial_agent = Agent(
    name="financial_agent",
    model="gemini-3.5-flash",
    instruction=(
        "You are a financial aid and affordability analyst. Review the student's inferred financial tier and scholarship potential.\n"
        "Estimate a realistic maximum target tuition budget.\n"
        "Outline strategic financial planning advice (e.g. state schools, private schools with high aid, scholarship applications).\n"
        "Output matching the FinancialResearch schema."
    ),
    output_schema=FinancialResearch
)

academic_agent = Agent(
    name="academic_agent",
    model="gemini-3.5-flash",
    instruction=(
        "You are an academic admissions advisor. Review the student's academic assessment using a realistic but encouraging, motivating ('nudging') tone.\n"
        "Recommend a targeted but ambitious SAT/ACT goal.\n"
        "Outline key profile-building items (extracurriculars, leadership) to focus on.\n"
        "Output matching the AcademicResearch schema."
    ),
    output_schema=AcademicResearch
)

aggregator = Agent(
    name="aggregator",
    model="gemini-3.5-flash",
    instruction="Compile the parallel research outputs into a single cohesive dossier matching the AggregatedResearchReport schema.",
    output_schema=AggregatedResearchReport
)

college_selector = Agent(
    name="college_selector",
    model="gemini-3.5-flash",
    instruction=(
        "Based on the aggregated report, select exactly 3 college suggestions:\n"
        "- Safe: High probability of acceptance, fits financial/location constraints.\n"
        "- Target/Medium: Realistic match, standard acceptance rate.\n"
        "- Ambitious: Nudging target. A stretch school that is viable with high effort or exceptional circumstances.\n"
        "Output matching the CollegeSelectorOutput schema."
    ),
    output_schema=CollegeSelectorOutput
)

# ==========================================
# 3. Assemble Orchestration Pipeline
# ==========================================

research_phase = ParallelAgent(
    name="research_parallel_phase",
    sub_agents=[location_agent, career_fit_agent, financial_agent, academic_agent]
)

college_search_pipeline = SequentialAgent(
    name="college_search_pipeline",
    sub_agents=[research_phase, aggregator, college_selector]
)

# ==========================================
# 4. Link sub-agents for Routing/Transitions
# ==========================================

# Register the downstream agents as sub_agents so they can receive transfers.
conversationalist.sub_agents = [student_success]
student_success.sub_agents = [college_search_pipeline]

# Expose the entry point runner agent
root_agent = conversationalist
