# Database Schema

## PostgreSQL Tables

### `candidates`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID PK | |
| `name` | VARCHAR(255) | |
| `email` | VARCHAR(255) UNIQUE | |
| `phone` | VARCHAR(50) | |
| `location` | JSONB | `{city, country, remote}` |
| `summary` | TEXT | |
| `years_experience` | NUMERIC(4,1) | |
| `created_at` | TIMESTAMPTZ | |
| `updated_at` | TIMESTAMPTZ | |

### `resumes`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID PK | |
| `candidate_id` | UUID FK → candidates | |
| `file_path` | TEXT | Storage path |
| `file_type` | VARCHAR(10) | pdf \| docx \| txt |
| `raw_text` | TEXT | Extracted text |
| `parsed_data` | JSONB | Full parsed output |
| `parse_version` | VARCHAR(20) | Pipeline version |
| `created_at` | TIMESTAMPTZ | |

### `experiences`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID PK | |
| `candidate_id` | UUID FK | |
| `company` | VARCHAR(255) | |
| `title` | VARCHAR(255) | |
| `start_date` | DATE | |
| `end_date` | DATE | nullable = current |
| `description` | TEXT | |
| `skills_used` | UUID[] | FK → skills |

### `educations`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID PK | |
| `candidate_id` | UUID FK | |
| `institution` | VARCHAR(255) | |
| `degree` | VARCHAR(255) | |
| `field_of_study` | VARCHAR(255) | |
| `start_year` | SMALLINT | |
| `end_year` | SMALLINT | |
| `gpa` | NUMERIC(3,2) | |

### `skills`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID PK | |
| `name` | VARCHAR(255) UNIQUE | Canonical name |
| `taxonomy_id` | VARCHAR(100) | ESCO/O*NET ID |
| `category` | VARCHAR(100) | |
| `parent_id` | UUID FK self-ref | |
| `aliases` | TEXT[] | Synonyms |
| `embedding` | VECTOR(384) | pgvector |

### `candidate_skills`
| Column | Type | Notes |
|--------|------|-------|
| `candidate_id` | UUID FK | |
| `skill_id` | UUID FK | |
| `proficiency` | SMALLINT | 1–5 |
| `years` | NUMERIC(4,1) | |
| `source` | VARCHAR(50) | resume \| inferred |

### `jobs`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID PK | |
| `title` | VARCHAR(255) | |
| `company` | VARCHAR(255) | |
| `description` | TEXT | |
| `required_skills` | JSONB | `[{skill_id, min_proficiency}]` |
| `min_experience_years` | NUMERIC(4,1) | |
| `embedding` | VECTOR(384) | pgvector |

### `matches`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID PK | |
| `candidate_id` | UUID FK | |
| `job_id` | UUID FK | |
| `overall_score` | NUMERIC(5,4) | 0–1 |
| `skill_score` | NUMERIC(5,4) | |
| `experience_score` | NUMERIC(5,4) | |
| `education_score` | NUMERIC(5,4) | |
| `gap_analysis` | JSONB | Missing skills |
| `created_at` | TIMESTAMPTZ | |

### `processing_jobs`
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID PK | Celery task ID |
| `type` | VARCHAR(50) | parse \| batch \| match |
| `status` | VARCHAR(20) | queued → processing → completed \| failed |
| `payload` | JSONB | Input metadata |
| `result` | JSONB | Output or error |
| `created_at` | TIMESTAMPTZ | |
| `completed_at` | TIMESTAMPTZ | |
