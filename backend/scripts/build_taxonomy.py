import json
import uuid
from pathlib import Path
from typing import Any

# Domains and skills definition
RAW_TAXONOMY = {
    "Software Engineering": {
        "Backend Development": [
            ("Python", "esco:S0001", ["python3", "py", "cpython"], "High-level, interpreted programming language widely used in backend, data science, and scripting."),
            ("Java", "esco:S0004", ["java8", "java11", "java17", "java21", "jvm"], "Object-oriented, class-based programming language for enterprise backend systems."),
            ("Go", "esco:S0005", ["golang", "go-lang"], "Statically typed, compiled language developed by Google known for concurrency and simplicity."),
            ("Rust", "esco:S0006", ["rust-lang"], "Systems programming language focused on memory safety, concurrency, and zero-cost abstractions."),
            ("C#", "esco:S0007", ["csharp", "c-sharp", ".net c#"], "Modern object-oriented language developed by Microsoft for the .NET ecosystem."),
            ("C++", "esco:S0008", ["cpp", "cplusplus", "c/c++"], "High-performance general-purpose systems programming language with low-level memory control."),
            ("Node.js", "esco:S0009", ["node", "nodejs", "server-side javascript"], "Asynchronous event-driven JavaScript runtime built on Chrome's V8 engine."),
            ("FastAPI", "esco:S0010", ["fast api", "fastapi framework"], "Modern, high-performance web framework for building APIs with Python and async/await."),
            ("Django", "esco:S0011", ["django framework", "django rest framework", "drf"], "High-level Python web framework that encourages rapid development and clean design."),
            ("Spring Boot", "esco:S0013", ["springboot", "spring-boot", "spring framework"], "Convention-over-configuration Java framework for building microservices and web apps."),
            ("Express.js", "esco:S0014", ["express", "expressjs"], "Minimalist web framework for Node.js backend services and REST APIs."),
            ("Ruby on Rails", "esco:S0015", ["rails", "ror"], "Server-side web application framework written in Ruby following the MVC pattern."),
            ("PHP", "esco:S0016", ["php8", "modern php"], "Popular general-purpose scripting language suited for web development.")
        ],
        "Frontend Development": [
            ("JavaScript", "esco:S0002", ["js", "ecmascript", "es6", "vanilla js"], "Core programming language of the modern web for dynamic client-side interactions."),
            ("TypeScript", "esco:S0003", ["ts", "typescript 5"], "Strict syntactical superset of JavaScript adding static type definitions."),
            ("React", "esco:S0012", ["reactjs", "react.js", "react core"], "Declarative component-based UI library for web interfaces developed by Meta."),
            ("Next.js", "esco:S0017", ["nextjs", "next.js", "next 14"], "Production React framework with SSR, SSG, server components, and API routes."),
            ("Vue.js", "esco:S0018", ["vue", "vuejs", "vue 3"], "Progressive JavaScript framework for building user interfaces and SPAs."),
            ("Angular", "esco:S0019", ["angularjs", "angular 17", "ng"], "TypeScript-based open-source platform for building scalable web applications."),
            ("Svelte", "esco:S0023", ["sveltejs", "sveltekit"], "Compiler-based framework that converts declarative components into efficient vanilla JavaScript."),
            ("Tailwind CSS", "esco:S0024", ["tailwind", "tailwindcss"], "Utility-first CSS framework for rapid modern UI development."),
            ("HTML5", "esco:S0025", ["html", "semantic html"], "Standard markup language for documents designed to be displayed in web browsers."),
            ("CSS3", "esco:S0026", ["css", "sass", "scss", "modern css"], "Style sheet language used for describing the presentation of web documents."),
            ("Redux", "esco:S0027", ["redux toolkit", "rtk"], "Predictable state container for JavaScript applications.")
        ],
        "Mobile Development": [
            ("React Native", "esco:S0028", ["rn", "react-native"], "Cross-platform framework for building native iOS and Android apps with React."),
            ("Flutter", "esco:S0029", ["flutter/dart", "flutter sdk"], "Google's UI toolkit for building natively compiled mobile, web, and desktop apps from a single codebase."),
            ("Swift", "esco:S0032", ["swiftui", "apple swift"], "Modern programming language developed by Apple for iOS and macOS app development."),
            ("Kotlin", "esco:S0033", ["kotlin android", "jetpack compose"], "Modern, expressive language that is the premier choice for native Android development.")
        ],
        "Distributed Systems & APIs": [
            ("REST APIs", "esco:S0034", ["rest", "restful", "restful api", "web api"], "Architectural style for designing networked applications over HTTP."),
            ("GraphQL", "esco:S0035", ["gql", "graphql api", "apollo graphql"], "Query language and runtime for APIs that lets clients request exactly the data they need."),
            ("gRPC", "esco:S0036", ["grpc", "protobuf", "protocol buffers"], "High-performance, open-source universal RPC framework developed by Google."),
            ("Apache Kafka", "esco:S0037", ["kafka", "confluent kafka", "event streaming"], "Distributed event store and stream-processing platform for high-throughput pipelines."),
            ("RabbitMQ", "esco:S0038", ["amqp", "rabbitmq broker"], "Open-source message broker software implementing the Advanced Message Queuing Protocol."),
            ("Microservices", "esco:S0039", ["microservice architecture", "distributed services"], "Architectural pattern arranging an application as a collection of loosely coupled services.")
        ]
    },
    "Cloud & DevOps": {
        "Cloud Platforms": [
            ("AWS", "esco:S0060", ["amazon web services", "aws cloud", "amazon aws"], "Comprehensive, evolving cloud computing platform provided by Amazon."),
            ("Google Cloud Platform", "esco:S0061", ["gcp", "google cloud"], "Suite of cloud computing services running on the same infrastructure Google uses for end-user products."),
            ("Microsoft Azure", "esco:S0062", ["azure", "ms azure"], "Cloud computing platform and services managed by Microsoft across a global network of data centers.")
        ],
        "Containers & Orchestration": [
            ("Docker", "esco:S0030", ["containerization", "docker engine", "dockerfile"], "Platform for developing, shipping, and running applications inside isolated containers."),
            ("Kubernetes", "esco:S0031", ["k8s", "kube", "kubernetes cluster"], "Open-source container orchestration system for automating deployment, scaling, and management."),
            ("Helm", "esco:S0063", ["helm charts", "k8s helm"], "Package manager for Kubernetes that helps define, install, and upgrade complex applications."),
            ("Docker Compose", "esco:S0064", ["compose", "docker-compose"], "Tool for defining and running multi-container Docker applications.")
        ],
        "Infrastructure as Code (IaC)": [
            ("Terraform", "esco:S0065", ["hcl", "hashicorp terraform"], "Infrastructure as code tool that lets you provision and manage any cloud or service."),
            ("Ansible", "esco:S0066", ["ansible playbooks", "red hat ansible"], "Open-source IT automation tool for configuration management, deployment, and orchestration."),
            ("CloudFormation", "esco:S0067", ["aws cfn", "cloud formation"], "AWS service for modeling and setting up Amazon Web Services resources with templates.")
        ],
        "CI/CD & Automation": [
            ("GitHub Actions", "esco:S0068", ["gh actions", "github ci"], "Automated continuous integration and continuous delivery platform directly in GitHub."),
            ("GitLab CI", "esco:S0069", ["gitlab ci/cd", "gitlab pipelines"], "Integrated CI/CD platform provided within GitLab repositories."),
            ("Jenkins", "esco:S0070", ["jenkins ci", "jenkins pipeline"], "Extensible open-source automation server for building, testing, and deploying software.")
        ],
        "Observability & Reliability": [
            ("Prometheus", "esco:S0071", ["promql", "prometheus monitoring"], "Open-source monitoring system and time series database for cloud-native metrics."),
            ("Grafana", "esco:S0072", ["grafana dashboards", "grafana cloud"], "Multi-platform analytics and interactive visualization web application for time-series metrics."),
            ("Datadog", "esco:S0073", ["datadog apm", "datadog agent"], "Observability service providing full-stack monitoring of servers, databases, tools, and services."),
            ("OpenTelemetry", "esco:S0074", ["otel", "opentelemetry sdk"], "Vendor-neutral open standard for collecting distributed traces, metrics, and logs.")
        ]
    },
    "Data Science & AI": {
        "Machine Learning & Deep Learning": [
            ("PyTorch", "esco:S0040", ["pytorch", "torch", "libtorch"], "Open-source machine learning framework based on the Torch library widely used for deep learning and research."),
            ("TensorFlow", "esco:S0041", ["tf", "tensorflow 2", "keras"], "End-to-end open-source machine learning platform developed by Google."),
            ("Scikit-Learn", "esco:S0043", ["sklearn", "scikit"], "Machine learning library for Python featuring classification, regression, and clustering algorithms."),
            ("Hugging Face", "esco:S0044", ["hf", "transformers", "huggingface"], "AI ecosystem and hub providing thousands of pre-trained transformer models and datasets."),
            ("OpenCV", "esco:S0045", ["cv2", "computer vision"], "Open-source computer vision and machine learning software library for visual computing.")
        ],
        "Generative AI & LLMs": [
            ("LangChain", "esco:S0042", ["langchain framework", "langgraph"], "Framework designed to simplify the creation of applications using large language models."),
            ("LlamaIndex", "esco:S0046", ["gpt index", "llama-index"], "Data framework for connecting custom data sources to large language models."),
            ("Retrieval-Augmented Generation", "esco:S0047", ["rag", "rag pipelines", "vector search rag"], "Architecture pattern that enhances LLMs by retrieving relevant contextual knowledge from external stores."),
            ("Prompt Engineering", "esco:S0048", ["prompt design", "few-shot prompting", "cot"], "Discipline of structuring inputs to elicit accurate, desired outputs from generative AI models.")
        ],
        "Data Engineering & Big Data": [
            ("Apache Spark", "esco:S0049", ["spark", "pyspark", "spark sql"], "Unified analytics engine for large-scale data processing and distributed computing."),
            ("Apache Airflow", "esco:S0052", ["airflow", "airflow dags"], "Platform created community-wide to programmatically author, schedule, and monitor workflows."),
            ("dbt", "esco:S0053", ["data build tool", "dbt core", "dbt cloud"], "Data transformation tool that enables data analysts and engineers to transform data in warehouse using SQL."),
            ("Pandas", "esco:S0054", ["pd", "pandas dataframe"], "Fast, powerful, flexible, and easy-to-use open-source data analysis and manipulation tool."),
            ("NumPy", "esco:S0055", ["np", "numerical python"], "Fundamental package for scientific computing with Python supporting multi-dimensional arrays.")
        ],
        "Data Analytics & BI": [
            ("SQL", "esco:S0056", ["structured query language", "ansi sql", "t-sql"], "Domain-specific language used in programming and designed for managing data in relational databases."),
            ("Tableau", "esco:S0057", ["tableau desktop", "tableau server"], "Visual analytics platform transforming the way people use data to solve problems."),
            ("Power BI", "esco:S0058", ["microsoft power bi", "dax"], "Business analytics service by Microsoft delivering actionable insights with interactive visualizations."),
            ("Snowflake", "esco:S0059", ["snowflake data cloud", "snowflake db"], "Cloud-based data storage and analytics service commonly referred to as data warehouse-as-a-service.")
        ]
    },
    "Databases & Storage": {
        "Relational Databases": [
            ("PostgreSQL", "esco:S0020", ["postgres", "pg", "psql", "postgresql db"], "Powerful, open-source object-relational database system with strong ACID compliance."),
            ("MySQL", "esco:S0021", ["mysql server", "mysql 8"], "Widely used open-source relational database management system powered by Oracle."),
            ("SQLite", "esco:S0075", ["sqlite3", "embedded sql"], "C-language library implementing a small, fast, self-contained, high-reliability SQL database engine."),
            ("Microsoft SQL Server", "esco:S0076", ["mssql", "sql server"], "Relational database management system developed by Microsoft for enterprise storage.")
        ],
        "NoSQL & Document Databases": [
            ("MongoDB", "esco:S0077", ["mongo", "mongodb atlas"], "Source-available cross-platform document-oriented database program classified as NoSQL."),
            ("Cassandra", "esco:S0078", ["apache cassandra", "cql"], "Free and open-source, distributed, wide-column store NoSQL database management system."),
            ("DynamoDB", "esco:S0079", ["amazon dynamodb", "aws dynamodb"], "Fully managed proprietary NoSQL database service that supports key-value and document data structures.")
        ],
        "In-Memory & Caching": [
            ("Redis", "esco:S0022", ["redis cache", "redis cluster"], "Open-source, in-memory data structure store used as a database, cache, message broker, and streaming engine.")
        ],
        "Search & Vector Databases": [
            ("Elasticsearch", "esco:S0080", ["elastic", "es", "elk search"], "Distributed, JSON-based search and analytics engine designed for horizontal scalability and high reliability."),
            ("Pinecone", "esco:S0081", ["pinecone vector db", "pinecone io"], "Managed, cloud-native vector database designed for high-performance vector search and semantic retrieval."),
            ("ChromaDB", "esco:S0082", ["chroma", "chroma vector database"], "Open-source AI-native embedding database used for building LLM applications with embeddings.")
        ]
    },
    "Cybersecurity & Identity": {
        "Application & Network Security": [
            ("OWASP", "esco:S0083", ["owasp top 10", "appsec"], "Global standard and community guidelines for secure web application development and vulnerability prevention."),
            ("Penetration Testing", "esco:S0084", ["pen testing", "ethical hacking", "red teaming"], "Authorized simulated cyberattack on a computer system performed to evaluate security."),
            ("Cryptography", "esco:S0085", ["encryption", "tls/ssl", "public key cryptography"], "Practice and study of techniques for secure communication in the presence of adversarial third parties.")
        ],
        "Identity & Access Management": [
            ("OAuth 2.0", "esco:S0086", ["oauth2", "oauth"], "Industry-standard protocol for authorization providing specific authorization flows for web, desktop, and mobile."),
            ("OpenID Connect", "esco:S0087", ["oidc", "openid"], "Simple identity layer on top of the OAuth 2.0 protocol enabling client applications to verify user identity."),
            ("JWT", "esco:S0088", ["json web tokens", "jwt tokens"], "Compact, URL-safe means of representing claims to be transferred between two parties.")
        ]
    },
    "Architecture, Testing & Quality": {
        "Software Architecture": [
            ("System Design", "esco:S0089", ["high-level design", "hld", "scalability"], "Process of defining architecture, modules, interfaces, and data for a system to satisfy specified requirements."),
            ("Domain-Driven Design", "esco:S0090", ["ddd", "strategic design"], "Software design approach focusing on modeling software to match a domain according to input from domain experts."),
            ("Event-Driven Architecture", "esco:S0091", ["eda", "event sourcing", "cqrs"], "Software architecture pattern promoting the production, detection, consumption of, and reaction to events.")
        ],
        "Testing & QA": [
            ("PyTest", "esco:S0092", ["pytest framework", "python testing"], "Robust testing framework that makes it easy to write small, readable tests in Python."),
            ("Jest", "esco:S0093", ["jestjs", "javascript testing"], "Delightful JavaScript testing framework with a focus on simplicity and support for Babel, TypeScript, Node, React."),
            ("Cypress", "esco:S0094", ["cypress.io", "cypress e2e"], "Next-generation front-end testing tool built for the modern web for unit, integration, and E2E tests."),
            ("Playwright", "esco:S0095", ["playwright e2e", "microsoft playwright"], "Cross-language library to automate Chromium, Firefox, and WebKit with a single API for end-to-end testing.")
        ],
        "Tools & Methodologies": [
            ("Git", "esco:S0050", ["git vcs", "version control", "github", "gitlab"], "Distributed version control system designed to handle everything from small to very large projects with speed and efficiency."),
            ("Linux", "esco:S0051", ["unix", "bash", "linux shell", "ubuntu"], "Open-source Unix-like operating system kernel powering the vast majority of server infrastructure."),
            ("Agile & Scrum", "esco:S0096", ["scrum", "sprints", "agile development"], "Iterative approach to project management and software development that helps teams deliver value faster.")
        ]
    }
}

def build_taxonomy() -> None:
    skills_flat: list[dict[str, Any]] = []
    hierarchy_tree: dict[str, dict[str, list[str]]] = {}

    # Generate deterministic UUIDs for skills
    for domain, subdomains in RAW_TAXONOMY.items():
        hierarchy_tree[domain] = {}
        for subdomain, skill_tuples in subdomains.items():
            hierarchy_tree[domain][subdomain] = []
            for name, tax_id, aliases, desc in skill_tuples:
                node_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"skill.hireflow.internal/{name}"))
                skills_flat.append({
                    "id": node_id,
                    "name": name,
                    "taxonomy_id": tax_id,
                    "domain": domain,
                    "category": subdomain,
                    "aliases": aliases,
                    "description": desc,
                })
                hierarchy_tree[domain][subdomain].append(name)

    # Output paths
    Path("data/taxonomy").mkdir(parents=True, exist_ok=True)
    with open("data/taxonomy/skills.json", "w", encoding="utf-8") as f:
        json.dump(skills_flat, f, indent=2)

    with open("data/taxonomy/skill_hierarchy.json", "w", encoding="utf-8") as f:
        json.dump(hierarchy_tree, f, indent=2)

    print(f"Generated {len(skills_flat)} skills across {len(hierarchy_tree)} domains.")


if __name__ == "__main__":
    build_taxonomy()
