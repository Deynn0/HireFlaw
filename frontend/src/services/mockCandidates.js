/**
 * Pre-populated demo candidates and job listings.
 * Used when backend database is empty or running in local offline demo mode.
 */

export const MOCK_CANDIDATES = [
  {
    id: "a1111111-1111-1111-1111-111111111111",
    name: "Sarah Chen",
    role: "Senior Full-Stack Engineer",
    email: "sarah.chen@example.com",
    phone: "+1 (415) 892-4321",
    location: { city: "San Francisco", country: "United States", remote: true },
    summary: "Senior Full-Stack Engineer with 6+ years of experience building resilient microservices, high-throughput REST/GraphQL APIs, and reactive web applications with Python, FastAPI, React, and TypeScript.",
    years_experience: 6.5,
    created_at: "2026-09-01T10:00:00Z",
    is_sample: true,
    skills: ["Python", "FastAPI", "React", "TypeScript", "PostgreSQL", "Docker", "Redis", "Tailwind CSS", "GraphQL", "Git"],
    experience: [
      {
        title: "Lead Full-Stack Engineer",
        company: "Nexus Cloud Labs",
        start_date: "2022",
        end_date: "Present",
        description: "Architected microservices processing 40M+ events/day using FastAPI, Redis, and React 18 dashboards with sub-second response times."
      },
      {
        title: "Software Engineer",
        company: "Aether Systems",
        start_date: "2019",
        end_date: "2022",
        description: "Built RESTful API integrations and customer-facing components in React and TypeScript with 99.98% uptime."
      }
    ],
    education: [
      {
        degree: "B.S.",
        field: "Computer Science",
        institution: "University of California, Berkeley",
        start_year: 2015,
        end_year: 2019
      }
    ]
  },
  {
    id: "a2222222-2222-2222-2222-222222222222",
    name: "Marcus Vance",
    role: "Backend & Systems Engineer",
    email: "marcus.vance@example.com",
    phone: "+1 (206) 555-0198",
    location: { city: "Seattle", country: "United States", remote: true },
    summary: "Backend Systems Engineer specializing in distributed databases, asynchronous job queuing, and cloud service architectures using Python, PostgreSQL, Redis, and Docker.",
    years_experience: 4.0,
    created_at: "2026-09-02T11:30:00Z",
    is_sample: true,
    skills: ["Python", "PostgreSQL", "REST APIs", "Docker", "Git", "Redis", "Celery", "Linux", "Microservices"],
    experience: [
      {
        title: "Backend Engineer",
        company: "OmniScale Data",
        start_date: "2021",
        end_date: "Present",
        description: "Designed event-driven backend pipelines and optimized SQL queries to reduce latency by 45%."
      },
      {
        title: "Junior Python Developer",
        company: "Apex Tech",
        start_date: "2019",
        end_date: "2021",
        description: "Maintained REST API services and implemented automated test coverage with pytest."
      }
    ],
    education: [
      {
        degree: "B.S.",
        field: "Software Engineering",
        institution: "University of Washington",
        start_year: 2015,
        end_year: 2019
      }
    ]
  },
  {
    id: "a3333333-3333-3333-3333-333333333333",
    name: "Elena Rostova",
    role: "Lead Frontend React Specialist",
    email: "elena.rostova@example.com",
    phone: "+1 (312) 774-2109",
    location: { city: "Chicago", country: "United States", remote: false },
    summary: "Staff Frontend Specialist focused on modern React component design systems, accessibility (WCAG 2.1 AA), state management, and performance-critical web applications.",
    years_experience: 5.0,
    created_at: "2026-09-03T14:15:00Z",
    is_sample: true,
    skills: ["React", "JavaScript", "TypeScript", "HTML", "CSS", "Tailwind CSS", "Next.js", "Vite", "Figma"],
    experience: [
      {
        title: "Senior Frontend Engineer",
        company: "Vivid Interfaces",
        start_date: "2021",
        end_date: "Present",
        description: "Spearheaded redesign of design system components adopted by 14 product squads, increasing Lighthouse score to 98."
      },
      {
        title: "Frontend Developer",
        company: "Craft UI Studio",
        start_date: "2018",
        end_date: "2021",
        description: "Built responsive interfaces and micro-interactions in React and modern CSS."
      }
    ],
    education: [
      {
        degree: "B.A.",
        field: "Interactive Digital Media",
        institution: "Northwestern University",
        start_year: 2014,
        end_year: 2018
      }
    ]
  },
  {
    id: "a4444444-4444-4444-4444-444444444444",
    name: "David Kim",
    role: "AI & Machine Learning Engineer",
    email: "david.kim@example.com",
    phone: "+1 (650) 412-9843",
    location: { city: "Austin", country: "United States", remote: true },
    summary: "AI & Machine Learning Engineer with deep experience in LLM orchestration, semantic search embeddings, RAG pipelines, and deploying containerized inference servers.",
    years_experience: 3.5,
    created_at: "2026-09-04T09:20:00Z",
    is_sample: true,
    skills: ["Python", "FastAPI", "PyTorch", "LangChain", "Docker", "Vector DBs", "NLP", "Git", "PostgreSQL"],
    experience: [
      {
        title: "ML Engineer",
        company: "Cortex Intelligence",
        start_date: "2022",
        end_date: "Present",
        description: "Built document extraction and vector search workflows processing over 50,000 PDFs monthly."
      }
    ],
    education: [
      {
        degree: "M.S.",
        field: "Artificial Intelligence",
        institution: "UT Austin",
        start_year: 2020,
        end_year: 2022
      }
    ]
  },
  {
    id: "a5555555-5555-5555-5555-555555555555",
    name: "Aisha Patel",
    role: "Cloud & DevOps Infrastructure Specialist",
    email: "aisha.patel@example.com",
    phone: "+1 (404) 931-6780",
    location: { city: "New York", country: "United States", remote: true },
    summary: "Cloud Infrastructure & DevOps Engineer passionate about Infrastructure as Code, CI/CD automation, Docker/Kubernetes container orchestration, and multi-region AWS cloud security.",
    years_experience: 4.5,
    created_at: "2026-09-05T16:45:00Z",
    is_sample: true,
    skills: ["Docker", "Kubernetes", "AWS", "Terraform", "CI/CD", "Linux", "Python", "Git", "Monitoring"],
    experience: [
      {
        title: "DevOps Engineer",
        company: "Skyline Cloud Operations",
        start_date: "2021",
        end_date: "Present",
        description: "Automated multi-stage deployment pipelines and managed EKS clusters handling 10k requests/second."
      }
    ],
    education: [
      {
        degree: "B.S.",
        field: "Information Systems",
        institution: "Georgia Tech",
        start_year: 2016,
        end_year: 2020
      }
    ]
  }
];

export const MOCK_JOBS = [
  {
    id: "11111111-1111-1111-1111-111111111111",
    title: "Senior Full-Stack Engineer",
    company: "CloudScale AI",
    description: "Looking for an experienced engineer to build scalable web applications and AI agent integrations using Python, FastAPI, React, and TypeScript.",
    required_skills: [{ name: "Python" }, { name: "React" }, { name: "FastAPI" }, { name: "TypeScript" }, { name: "Docker" }],
    min_experience_years: 4.0
  },
  {
    id: "22222222-2222-2222-2222-222222222222",
    title: "Backend Python Developer",
    company: "Nexus Systems",
    description: "Develop high-throughput REST APIs, worker pipelines, and database architectures using Python, PostgreSQL, and Redis.",
    required_skills: [{ name: "Python" }, { name: "PostgreSQL" }, { name: "REST APIs" }, { name: "Git" }, { name: "Docker" }],
    min_experience_years: 2.5
  },
  {
    id: "33333333-3333-3333-3333-333333333333",
    title: "Frontend React Specialist",
    company: "Vivid Interfaces",
    description: "Craft responsive, interactive, and accessible web experiences with React, modern CSS, and component design systems.",
    required_skills: [{ name: "React" }, { name: "JavaScript" }, { name: "HTML" }, { name: "CSS" }, { name: "Tailwind CSS" }],
    min_experience_years: 3.0
  }
];
