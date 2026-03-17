SKILL_KEYWORDS: dict[str, list[str]] = {
    "languages": [
        "python", "java", "javascript", "typescript", "c", "c++", "c#",
        "go", "golang", "rust", "kotlin", "swift", "ruby", "php", "scala",
        "r", "matlab", "perl", "bash", "shell", "powershell", "dart",
    ],
    "frameworks": [
        "fastapi", "django", "flask", "spring", "spring boot", "express",
        "nestjs", "nextjs", "nuxtjs", "react", "angular", "vue", "svelte",
        "laravel", "rails", "asp.net", ".net", "hibernate", "junit",
        "pytest", "selenium", "cypress", "playwright",
    ],
    "databases": [
        "postgresql", "postgres", "mysql", "sqlite", "mariadb",
        "mongodb", "redis", "cassandra", "dynamodb", "firebase",
        "elasticsearch", "neo4j", "oracle", "mssql", "sql server",
        "supabase", "pinecone", "chroma", "weaviate",
    ],
    "cloud_devops": [
        "aws", "amazon web services", "azure", "gcp", "google cloud",
        "docker", "kubernetes", "k8s", "terraform", "ansible", "jenkins",
        "github actions", "gitlab ci", "circleci", "argocd", "helm",
        "prometheus", "grafana", "nginx", "apache", "linux",
        "ci/cd", "devops", "serverless", "lambda", "s3", "ec2",
    ],
    "data_ml": [
        "machine learning", "deep learning", "nlp", "natural language processing",
        "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn",
        "sklearn", "pandas", "numpy", "matplotlib", "seaborn", "plotly",
        "spark", "hadoop", "kafka", "airflow", "dbt", "mlflow",
        "hugging face", "transformers", "langchain", "openai", "llm",
        "data science", "data analysis", "tableau", "power bi",
    ],
    "tools": [
        "git", "github", "gitlab", "bitbucket", "jira", "confluence",
        "postman", "swagger", "openapi", "linux", "unix", "vscode",
        "intellij", "pycharm", "jupyter", "restful", "rest api",
        "graphql", "grpc", "microservices", "oauth", "jwt", "agile", "scrum",
    ],
}

# All keywords flattened for quick lookup
ALL_KEYWORDS: list[str] = [
    kw for kws in SKILL_KEYWORDS.values() for kw in kws
]
