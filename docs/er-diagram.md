# ER-диаграмма базы данных Юмакс CRM

```mermaid
erDiagram
    ROLES ||--o{ USERS : "1:N"
    USERS ||--o{ APPLICATIONS : "1:N (manager)"
    USERS ||--o{ COMMENTS_HISTORY : "1:N"
    SOURCES ||--o{ APPLICATIONS : "1:N"
    STATUSES ||--o{ APPLICATIONS : "1:N"
    COURSES ||--o{ APPLICATIONS : "1:N"
    APPLICATIONS ||--o{ COMMENTS_HISTORY : "1:N"

    ROLES { int role_id PK; string role_name; }
    USERS { int user_id PK; string full_name; string login UK; string password_hash; int role_id FK; boolean is_active; timestamp created_at; }
    SOURCES { int source_id PK; string source_name UK; }
    STATUSES { int status_id PK; string status_name UK; string color_code; int sort_order; }
    COURSES { int course_id PK; string course_name; string subject; string exam_type; int grade; string format; numeric price; date start_date; int free_seats; boolean is_active; }
    APPLICATIONS { int application_id PK; date created_at; string student_full_name; int grade; string parent_full_name; string phone; string email; int course_id FK; int source_id FK; int status_id FK; int manager_id FK; date next_contact_date; text comment; boolean is_deleted; timestamp updated_at; }
    COMMENTS_HISTORY { int comment_id PK; int application_id FK; int user_id FK; text comment_text; timestamp created_at; }
```
