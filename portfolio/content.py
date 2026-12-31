"""
All text about Amol's work, in one place.

To add a project, add a Project to PROJECTS. To change a contact detail, change the
constant. No template needs editing. Every statement here comes from the resume or
from the previous version of the site; please keep it that way.
"""

from dataclasses import dataclass

NAME = "Amol Pomaji"
JOB_TITLE = "Python Backend Developer"
TAGLINE = "Django & REST API Developer"
META_DESCRIPTION = (
    "Amol Pomaji is a Python backend developer in Mumbai who builds Django web "
    "applications, REST APIs and database-driven systems. View projects and get in touch."
)

EMAIL = "codewithpoma@gmail.com"
PHONES = [("+91 88286 25862", "+918828625862"), ("+91 82372 29614", "+918237229614")]
LOCATION = "Mumbai, Maharashtra, India"
GITHUB_URL = "https://github.com/pydjamolpomaji"
LINKEDIN_URL = "https://www.linkedin.com/in/amol-pomaji-786a4014b/"

NAVIGATION = [
    ("home", "Home"),
    ("about", "About"),
    ("skills", "Skills"),
    ("experience", "Experience"),
    ("projects", "Projects"),
    ("services", "Services"),
    ("contact", "Contact"),
]

SKILLS = [
    ("Backend", ["Python", "Django", "Django REST Framework", "Flask", "REST APIs"]),
    ("Databases", ["PostgreSQL", "MySQL", "SQLite", "SQL Server", "SQL"]),
    (
        "Frontend",
        [
            "HTML5",
            "CSS3",
            "JavaScript",
            "Tailwind CSS",
            "Bootstrap",
            "React (fundamentals)",
            "AngularJS (fundamentals)",
        ],
    ),
    ("Tools", ["Git", "GitHub", "Docker", "Linux", "Postman", "VS Code"]),
    ("Data and automation", ["Power BI", "Power Automate", "Workflows"]),
    ("Low-code platforms", ["Mendix", "Microsoft PowerApps", "Appollow System"]),
]


@dataclass(frozen=True)
class Job:
    title: str
    company: str
    location: str
    start: str
    end: str
    summary: str
    highlights: tuple


EXPERIENCE = [
    Job(
        title="Software Developer",
        company="Jackson & Frank India Pvt. Ltd.",
        location="Virar, Palghar",
        start="Dec 2023",
        end="May 2025",
        summary=(
            "Moved core business applications from a failed low-code platform "
            "(Appollow System) to Python and Django, and built the company website "
            "from scratch."
        ),
        highlights=(
            "Built a Resource Management Portal that gives multiple clients secure "
            "access to their documents.",
            "Implemented role-based authentication and authorization with Django’s "
            "built-in security system.",
            "Automated internal processes and reporting with Python scripts and "
            "Django workflows.",
            "Optimized database queries for faster document retrieval.",
        ),
    ),
    Job(
        title="PowerApps / Mendix Developer",
        company="OmnePresent Technologies Pvt. Ltd.",
        location="Pune",
        start="Jul 2021",
        end="Feb 2023",
        summary=(
            "Built enterprise web and mobile applications with Mendix and Microsoft "
            "PowerApps, covering data modeling, workflow automation, application "
            "security and third-party integrations."
        ),
        highlights=(
            "Modeled persistent and non-persistent domain entities for maintainable "
            "data structures.",
            "Implemented microflows, workflows and application security, with REST "
            "API and email integrations.",
            "Extended applications with custom Java and JavaScript actions.",
            "Built Canvas Apps and Model-Driven Apps in PowerApps.",
            "Used Power BI for data visualization and Power Automate for process "
            "automation.",
            "Worked with business analysts and QA teams to deliver "
            "production-ready applications.",
        ),
    ),
]

PROJECT_FILTERS = [
    ("all", "All"),
    ("python-django", "Python / Django"),
    ("mendix", "Mendix"),
    ("power-platform", "Power Platform"),
]


@dataclass(frozen=True)
class Project:
    slug: str
    title: str
    kind: str
    category: str  # one of the keys in PROJECT_FILTERS
    summary: str
    stack: tuple
    # A featured project gets its own page and needs the fields below.
    featured: bool = False
    context: str = ""
    features: tuple = ()
    engineering: tuple = ()
    github_url: str = ""
    demo_url: str = ""
    diagram: str = ""  # template with an architecture diagram


# InvoiceHub, Team Project Planner and KefaTech Website belong at the top of this
# list. They are not published yet because their repositories have not been reviewed.
PROJECTS = [
    Project(
        slug="resource-management-portal",
        title="Resource Management Portal",
        kind="Built at Jackson & Frank India",
        category="python-django",
        featured=True,
        summary=(
            "A multi-tenant document portal where each client signs in to their own "
            "workspace, with role-based access, version history and an audit log."
        ),
        stack=("Python", "Django", "REST API", "PostgreSQL"),
        context=(
            "Documents were shared with clients manually by email. The portal, "
            "integrated into the company website, gives each client a workspace to "
            "upload, preview and download documents."
        ),
        features=(
            "Separate workspaces for multiple clients",
            "Document upload, preview and download",
            "Version history for documents",
            "Activity tracking and audit log for compliance and security reviews",
        ),
        engineering=(
            "Role-based authentication and authorization control who can reach each "
            "document.",
            "PostgreSQL queries were optimized for faster document retrieval.",
            "Improvements were deployed together with the internal teams who use the "
            "portal.",
        ),
        diagram="portfolio/partials/diagram_portal.html",
    ),
    Project(
        slug="jackson-frank-website",
        title="Jackson & Frank Official Website",
        kind="Built at Jackson & Frank India",
        category="python-django",
        featured=True,
        summary=(
            "The official company website, built from scratch with country pages, "
            "hiring guides and a blog that business users manage themselves."
        ),
        stack=(
            "Python",
            "Django",
            "PostgreSQL",
            "HTML",
            "CSS",
            "JavaScript",
            "Bootstrap",
        ),
        context=(
            "The company’s earlier low-code platform had failed. The website was "
            "rebuilt in Django to give the business a stable, maintainable base."
        ),
        features=(
            "Country-specific pages, contractor pages and hiring guides",
            "Blog module with more than 25 SEO-friendly posts",
            "Custom admin interface for business users",
            "Secure sign-in with role-based access control",
        ),
        engineering=(
            "Django models and PostgreSQL queries were optimized to improve site "
            "performance.",
            "The site was deployed to a cloud environment with Git-based deployment.",
            "Requirements were gathered with management, and features were refined "
            "from their feedback.",
        ),
    ),
    Project(
        slug="developer-portfolio",
        title="Developer Portfolio",
        kind="Personal project",
        category="python-django",
        featured=True,
        summary=(
            "This website: a Django application with a validated contact form, spam "
            "protection, automated tests and environment-based configuration."
        ),
        stack=("Python", "Django", "HTML", "CSS", "JavaScript"),
        context=(
            "The site presents Amol’s work and takes enquiries. Its source code is "
            "public, so it also shows how a small Django project can be structured."
        ),
        features=(
            "Contact form with server-side validation and email notification",
            "Spam protection without a third-party service",
            "Light and dark themes",
            "Messages can be read and searched in the Django admin",
        ),
        engineering=(
            "Every message is stored before email is attempted, so an email failure "
            "never loses an enquiry.",
            "Secrets and server settings come from environment variables.",
            "Pages are built from reusable templates, with plain CSS and JavaScript "
            "and no front-end framework.",
        ),
        github_url="https://github.com/codewithpoma/amol_portfolio",
    ),
    Project(
        slug="hrms-time-attendance",
        title="HRMS: Time & Attendance Module",
        kind="Power Platform",
        category="power-platform",
        summary=(
            "Tracks employee attendance, shifts and related requests. Attendance and "
            "shift-change workflows run on Power Automate, with reporting in Power BI."
        ),
        stack=("Canvas App", "Power BI", "Power Automate", "SQL Server 2019"),
    ),
    Project(
        slug="medicine-donation-system",
        title="Medicine Donation System",
        kind="Mendix",
        category="mendix",
        summary=(
            "Lets users, pharmacies and NGOs manage medicine donations. It tracks "
            "donated medicines, maps them to NGOs and keeps a history, so that unused "
            "medicines can reach people in need."
        ),
        stack=("Mendix", "Microflows", "Email integration"),
    ),
    Project(
        slug="field-service-application",
        title="Field Service Application",
        kind="Mendix",
        category="mendix",
        summary=(
            "Manages end-to-end field operations, helping managers and supervisors "
            "monitor service teams and track resources."
        ),
        stack=(
            "Mendix",
            "Microflows",
            "REST API",
            "Email integration",
            "Map integration",
        ),
    ),
]


def featured_projects():
    return [project for project in PROJECTS if project.featured]


def other_projects():
    return [project for project in PROJECTS if not project.featured]


def get_project(slug):
    """Return the featured project with this slug, or None."""
    return next((p for p in featured_projects() if p.slug == slug), None)


SERVICES = [
    (
        "Django web applications",
        "Complete applications, from data model and admin to the pages people use.",
    ),
    (
        "REST API development",
        "Documented endpoints with authentication, validation and clear errors.",
    ),
    (
        "Backend development",
        "Business logic, background scripts and workflow automation in Python.",
    ),
    (
        "Database design",
        "Relational schemas and queries for PostgreSQL and MySQL.",
    ),
    (
        "API integration",
        "Connecting your application to payment, email and other third-party services.",
    ),
    (
        "SaaS applications",
        "Multi-tenant products with separate client workspaces and role-based access.",
    ),
    (
        "Website development",
        "Responsive business websites that your team can update without a developer.",
    ),
    (
        "Application maintenance",
        "Fixes, upgrades and performance work on Django applications you already run.",
    ),
]

CERTIFICATIONS = [
    "Python Certification, Naresh IT",
    "Web Technology: Django Framework, Naresh IT",
    "Mendix Rapid Certification",
    "Microsoft Certified: Power Platform Fundamentals",
    "Jira Certification Badge",
    "Be 10X: AI Tools & ChatGPT Workshop",
]

EDUCATION = [
    (
        "Bachelor of Engineering, Computer Science",
        "Dr. D. Y. Patil School of Engineering and Technology, Lohegaon, Pune",
        "2016 – 2019",
    ),
    (
        "Diploma in Computer Science (MSBTE)",
        "SVSMD’s Polytechnic College, Akkalkot, Solapur",
        "2014 – 2016",
    ),
]
