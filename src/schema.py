from typing import List, Optional

from pydantic import BaseModel, Field, ConfigDict


# ============================================================
# Evidence
# ============================================================

class EvidenceSchema(BaseModel):
    """
    Evidence showing where an extracted entity came from in the CV.
    """

    source_section: Optional[str] = Field(
        default=None,
        description=(
            "The CV section where this information was found, "
            "e.g. EXPERIENCE, PROJECTS, EDUCATION, VOLUNTEERING."
        ),
    )

    source_text: Optional[str] = Field(
        default=None,
        description=(
            "Short verbatim excerpt from the CV supporting this entity. "
            "Do not invent or paraphrase evidence."
        ),
    )


# ============================================================
# Contact Information
# ============================================================

class ContactInfoSchema(BaseModel):
    email: Optional[str] = Field(
        default=None,
        description="Candidate's email address if explicitly present.",
    )

    phone: Optional[str] = Field(
        default=None,
        description="Candidate's phone number if explicitly present.",
    )

    location: Optional[str] = Field(
        default=None,
        description="Candidate's city/country or location if explicitly present.",
    )

    linkedin: Optional[str] = Field(
        default=None,
        description="Candidate's LinkedIn URL if explicitly present.",
    )

    github: Optional[str] = Field(
        default=None,
        description="Candidate's GitHub URL if explicitly present.",
    )

    portfolio: Optional[str] = Field(
        default=None,
        description="Candidate's portfolio/personal website URL if explicitly present.",
    )


# ============================================================
# Links
# ============================================================

class LinkSchema(BaseModel):
    url: Optional[str] = Field(
        default=None,
        description=(
            "The exact URL explicitly shown in the CV, or null if a link is "
            "referenced but its destination cannot be read."
        ),
    )

    label: Optional[str] = Field(
        default=None,
        description="The visible link text or a short label from the CV.",
    )

    link_type: Optional[str] = Field(
        default=None,
        description=(
            "The link's purpose when identifiable, such as LinkedIn, GitHub, "
            "portfolio, certificate, project, publication, or other."
        ),
    )

    related_to: Optional[str] = Field(
        default=None,
        description=(
            "The project, certification, organization, or other item this URL "
            "is explicitly associated with, if any."
        ),
    )

    source_section: Optional[str] = Field(
        default=None,
        description="The CV section where the URL appears, if identifiable.",
    )


# ============================================================
# Skills
# ============================================================

class SkillCategorySchema(BaseModel):
    category_name: str = Field(
        description=(
            "A meaningful skill category based on the candidate's domain. "
            "Examples: Programming Languages, Data Analysis, Design Tools, "
            "CRM Tools, Cloud Platforms, Soft Skills, Languages."
        ),
    )

    skills_list: List[str] = Field(
        default_factory=list,
        description="Skills explicitly mentioned in the CV under this category.",
    )


# ============================================================
# Work Experience
# ============================================================

class ExperienceSchema(BaseModel):
    organization: Optional[str] = Field(
        default=None,
        description="Company, organization, institution, or employer name.",
    )

    role: Optional[str] = Field(
        default=None,
        description="Job title, position, internship title, or role.",
    )

    location: Optional[str] = Field(
        default=None,
        description="Work location if explicitly mentioned.",
    )

    period: Optional[str] = Field(
        default=None,
        description=(
            "Employment period exactly or approximately as stated in the CV, "
            "e.g. 'Jan 2024 – Mar 2025'."
        ),
    )

    tools_and_technologies: List[str] = Field(
        default_factory=list,
        description=(
            "Software, frameworks, platforms, technologies, methodologies, "
            "or tools explicitly associated with this experience."
        ),
    )

    responsibilities: List[str] = Field(
        default_factory=list,
        description=(
            "Tasks, duties, and responsibilities explicitly described in the CV."
        ),
    )

    achievements: List[str] = Field(
        default_factory=list,
        description=(
            "Explicit accomplishments, outcomes, improvements, awards, "
            "or successful results. Do not convert ordinary responsibilities "
            "into achievements."
        ),
    )

    metrics: List[str] = Field(
        default_factory=list,
        description=(
            "Explicit numerical or measurable information such as percentages, "
            "counts, scale, time saved, revenue, performance, GPA, rankings, "
            "or other measurable results."
        ),
    )

    evidence: Optional[EvidenceSchema] = Field(
        default=None,
        description="Evidence from the original CV supporting this experience.",
    )


# ============================================================
# Volunteering / Leadership / Community Activities
# ============================================================

class VolunteeringSchema(BaseModel):
    organization: Optional[str] = Field(
        default=None,
        description="Organization, community, university, or initiative name.",
    )

    role: Optional[str] = Field(
        default=None,
        description="Volunteer role, leadership role, instructor role, etc.",
    )

    location: Optional[str] = Field(
        default=None,
        description="Location if explicitly mentioned.",
    )

    period: Optional[str] = Field(
        default=None,
        description="Period or duration if explicitly mentioned.",
    )

    tools_and_technologies: List[str] = Field(
        default_factory=list,
        description="Tools or technologies explicitly associated with the activity.",
    )

    responsibilities: List[str] = Field(
        default_factory=list,
        description="Explicit responsibilities or activities.",
    )

    achievements: List[str] = Field(
        default_factory=list,
        description="Explicit achievements or outcomes.",
    )

    metrics: List[str] = Field(
        default_factory=list,
        description="Explicit measurable results or numerical information.",
    )

    evidence: Optional[EvidenceSchema] = Field(
        default=None,
        description="Evidence from the original CV supporting this activity.",
    )


# ============================================================
# Projects / Competitions / Hackathons
# ============================================================

class ProjectSchema(BaseModel):
    name: Optional[str] = Field(
        default=None,
        description="Project, competition, hackathon, campaign, or initiative name.",
    )

    type: Optional[str] = Field(
        default=None,
        description=(
            "Type of item if explicitly identifiable, e.g. Project, Hackathon, "
            "Competition, Research Project, Graduation Project."
        ),
    )

    domain_or_category: Optional[str] = Field(
        default=None,
        description=(
            "Industry or domain if explicitly identifiable, "
            "e.g. Finance, Healthcare, Education, E-commerce."
        ),
    )

    period: Optional[str] = Field(
        default=None,
        description="Project period if explicitly mentioned.",
    )

    tools_and_technologies: List[str] = Field(
        default_factory=list,
        description=(
            "Technologies, frameworks, libraries, APIs, platforms, "
            "software, or methods explicitly used."
        ),
    )

    description: Optional[str] = Field(
        default=None,
        description="Brief factual description supported by the CV.",
    )

    key_contributions: List[str] = Field(
        default_factory=list,
        description=(
            "Specific features built, tasks performed, responsibilities, "
            "or contributions explicitly described."
        ),
    )

    achievements: List[str] = Field(
        default_factory=list,
        description="Explicit achievements, awards, rankings, or outcomes.",
    )

    metrics: List[str] = Field(
        default_factory=list,
        description=(
            "Explicit numerical or measurable results such as model performance, "
            "dataset size, number of users, ranking, percentage, or scale."
        ),
    )

    evidence: Optional[EvidenceSchema] = Field(
        default=None,
        description="Evidence from the original CV supporting this project.",
    )


# ============================================================
# Education
# ============================================================

class EducationSchema(BaseModel):
    institution: Optional[str] = Field(
        default=None,
        description="University, college, school, or educational institution.",
    )

    degree: Optional[str] = Field(
        default=None,
        description="Degree, diploma, program, or field of study.",
    )

    period: Optional[str] = Field(
        default=None,
        description="Start/end dates or period if explicitly mentioned.",
    )

    details: List[str] = Field(
        default_factory=list,
        description=(
            "Additional explicit details such as GPA, honors, coursework, "
            "academic activities, or achievements."
        ),
    )

    metrics: List[str] = Field(
        default_factory=list,
        description=(
            "Explicit educational metrics such as GPA, ranking, percentage, "
            "or other numerical academic results."
        ),
    )

    evidence: Optional[EvidenceSchema] = Field(
        default=None,
        description="Evidence from the original CV supporting this education entry.",
    )


# ============================================================
# Certifications
# ============================================================

class CertificationSchema(BaseModel):
    name: Optional[str] = Field(
        default=None,
        description="Certification or certificate name.",
    )

    issuer: Optional[str] = Field(
        default=None,
        description="Issuing organization if explicitly mentioned.",
    )

    date: Optional[str] = Field(
        default=None,
        description="Issue or completion date if explicitly mentioned.",
    )

    credential_id: Optional[str] = Field(
        default=None,
        description="Credential ID if explicitly mentioned.",
    )

    credential_url: Optional[str] = Field(
        default=None,
        description="Credential URL if explicitly mentioned.",
    )

    evidence: Optional[EvidenceSchema] = Field(
        default=None,
        description="Evidence from the original CV supporting this certification.",
    )


# ============================================================
# Languages
# ============================================================

class LanguageSchema(BaseModel):
    language: Optional[str] = Field(
        default=None,
        description="Language name.",
    )

    proficiency: Optional[str] = Field(
        default=None,
        description=(
            "Proficiency level if explicitly stated, e.g. Native, Fluent, "
            "Professional, Intermediate, A2, B2."
        ),
    )

    evidence: Optional[EvidenceSchema] = Field(
        default=None,
        description="Evidence from the original CV supporting this language.",
    )


# ============================================================
# Candidate Profile
# ============================================================

class CandidateProfile(BaseModel):
    name: Optional[str] = Field(
        default=None,
        description="Candidate's full name exactly as stated in the CV.",
    )

    contact_info: ContactInfoSchema = Field(
        default_factory=ContactInfoSchema,
        description="Candidate contact information.",
    )

    links: List[LinkSchema] = Field(
        default_factory=list,
        description=(
            "Every explicit URL in the CV, including social profiles, portfolios, "
            "repositories, project pages, publications, and certificate links."
        ),
    )

    professional_summary: Optional[str] = Field(
        default=None,
        description=(
            "Professional summary/profile exactly supported by the CV. "
            "Do not generate a new summary if one is not present."
        ),
    )

    skills: List[SkillCategorySchema] = Field(
        default_factory=list,
        description=(
            "Skills grouped into meaningful domain-specific categories."
        ),
    )

    work_experience: List[ExperienceSchema] = Field(
        default_factory=list,
        description="Professional employment, internship, or work experience.",
    )

    volunteering: List[VolunteeringSchema] = Field(
        default_factory=list,
        description=(
            "Volunteer work, student activities, community activities, "
            "leadership, instructor roles, or similar non-employment activities."
        ),
    )

    projects_and_competitions: List[ProjectSchema] = Field(
        default_factory=list,
        description=(
            "Projects, competitions, hackathons, research projects, "
            "graduation projects, and similar activities."
        ),
    )

    education: List[EducationSchema] = Field(
        default_factory=list,
        description="Educational background.",
    )

    certifications: List[CertificationSchema] = Field(
        default_factory=list,
        description="Professional or academic certifications.",
    )

    languages: List[LanguageSchema] = Field(
        default_factory=list,
        description="Human languages and their explicitly stated proficiency levels.",
    )


# ============================================================
# Document Metadata
# ============================================================

class DocumentMetadata(BaseModel):
    source_type: str = Field(
        default="CV",
        description="Type of source document.",
    )

    schema_version: str = Field(
        default="2.1",
        description="Version of the structured CV schema.",
    )

    parser: str = Field(
        default="PyMuPDF + Gemini",
        description="Pipeline used to extract and structure the document.",
    )

    model: Optional[str] = Field(
        default=None,
        description="LLM model used for semantic extraction.",
    )


# ============================================================
# Final Response
# ============================================================

class CandidateMetadataResponse(BaseModel):
    """
    Final structured representation returned by the CV parser.
    """

    model_config = ConfigDict(extra="forbid")

    candidate: CandidateProfile = Field(
        description="Structured candidate profile extracted from the CV.",
    )

    document_metadata: DocumentMetadata = Field(
        default_factory=DocumentMetadata,
        description="Metadata about the extraction process.",
    )