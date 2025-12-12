<!--
Sync Impact Report:
Version change: [unversioned] → 1.0.0
Added sections:
  - All core principles (5)
  - Technology Standards
  - Development Workflow
  - Governance
Templates requiring updates: ✅ All templates reviewed
Follow-up TODOs: None
-->

# my-speckit-project Constitution

## Core Principles

### I. Test-First Development (NON-NEGOTIABLE)

Test-Driven Development (TDD) is mandatory for all features:
- Tests MUST be written before implementation code
- Red-Green-Refactor cycle strictly enforced: Write failing test → Implement minimal code → Refactor
- User approval required on test cases before implementation begins
- Coverage requirements: Minimum 80% code coverage for all modules
- Unit tests for business logic, integration tests for API contracts

**Rationale**: Test-first development catches bugs early, improves design, provides living documentation, and ensures code maintainability.

### II. API-First Design

All features begin with API contract definition:
- OpenAPI/Swagger specifications MUST be written before implementation
- API contracts require review and approval before backend development
- Frontend and backend teams work from the same API specification
- Breaking changes require explicit versioning and migration paths
- API documentation auto-generated from specifications

**Rationale**: API-first design enables parallel frontend/backend development, reduces integration issues, and provides clear contracts between services.

### III. Technology Stack Standards

**Backend Services** (Java & Python):
- Java for performance-critical services and complex business logic
- Python for data processing, scripting, and rapid prototyping
- Each service language choice MUST be justified based on use case
- Shared libraries permitted only when solving common cross-service needs
- Consistent logging, monitoring, and error handling across both stacks

**Frontend** (React & React Router 7):
- React 18+ for all UI components
- React Router 7 for all routing and navigation
- TypeScript required for type safety
- Component-based architecture with clear separation of concerns
- Consistent styling approach (CSS modules, styled-components, or Tailwind)

**Rationale**: Standardized technology choices reduce cognitive load, improve maintainability, and enable team members to work across different parts of the codebase.

### IV. Component Architecture

**Frontend Components**:
- Atomic design methodology: atoms → molecules → organisms → templates → pages
- Components MUST be reusable, testable, and documented
- Props validation required (TypeScript interfaces)
- Storybook documentation for all shared components

**Backend Services**:
- Clean architecture layers: Controllers → Services → Repositories
- Dependency injection for testability
- Single Responsibility Principle strictly enforced
- Database access only through repository layer

**Rationale**: Clear architectural patterns ensure consistency, maintainability, and testability across the codebase.

### V. Code Quality & Observability

**Quality Standards**:
- Code reviews mandatory for all changes
- Automated linting and formatting (ESLint, Prettier for frontend; Checkstyle/Black for backend)
- No commented-out code in main branch
- Clear, self-documenting code with minimal comments (code explains "what", comments explain "why")

**Observability**:
- Structured logging required (JSON format)
- Request tracing across services (correlation IDs)
- Metrics collection for performance monitoring
- Error tracking and alerting configured
- Health check endpoints for all services

**Rationale**: High code quality prevents technical debt, while observability enables quick debugging and system reliability.

## Technology Standards

### Backend Technology Requirements

**Java Services**:
- Java 17+ LTS versions only
- Spring Boot 3.x framework
- Gradle or Maven for build management
- JUnit 5 + Mockito for testing

**Python Services**:
- Python 3.11+ only
- FastAPI or Flask for web services
- Poetry or pip-tools for dependency management
- pytest + pytest-mock for testing

**Shared Requirements**:
- Docker containerization for all services
- REST APIs with JSON payloads
- PostgreSQL or MySQL for relational data
- Redis for caching where appropriate

### Frontend Technology Requirements

- React 18+
- React Router 7 for routing
- TypeScript 5+
- Vite or similar modern build tool
- React Testing Library + Vitest for testing
- Axios or Fetch API for HTTP requests

## Development Workflow

### Feature Development Process

1. **Specification**: Define feature requirements and acceptance criteria
2. **API Design**: Create OpenAPI specification and get approval
3. **Test Design**: Write test cases for frontend and backend, get user approval
4. **Implementation**: Develop following TDD principles
5. **Code Review**: Peer review before merge
6. **Integration Testing**: Verify frontend-backend integration
7. **Documentation**: Update user and developer documentation

### Code Review Requirements

- At least one approval required for merge
- Reviewer checks: Tests pass, code follows principles, API contracts maintained, documentation updated
- No merge without CI passing
- All feedback addressed or explicitly acknowledged

### Quality Gates

**Pre-merge checks**:
- All tests passing (unit + integration)
- Code coverage ≥ 80%
- No linting errors
- Build succeeds
- API contracts validated

**Pre-deployment checks**:
- Staging environment validation
- Performance benchmarks met
- Security scan passed
- Documentation updated

## Governance

### Amendment Process

This Constitution supersedes all other development practices and guidelines.

**To amend the Constitution**:
1. Proposed changes documented with rationale
2. Team discussion and consensus building
3. Version bump following semantic versioning:
   - **MAJOR**: Backward incompatible changes (removing/redefining principles)
   - **MINOR**: New principles or material expansions
   - **PATCH**: Clarifications, wording improvements, typo fixes
4. Update all dependent templates and documentation
5. Announce changes to entire team
6. Migration plan if breaking changes impact existing code

### Compliance & Enforcement

- All pull requests MUST be reviewed for Constitution compliance
- Automated checks enforce quality gates where possible
- Any deviation from principles requires explicit justification in PR description
- Team leads responsible for ensuring adherence
- Quarterly review of Constitution effectiveness

### Version Control

- Constitution changes tracked in version control
- Change log maintained for all amendments
- Templates automatically synced with Constitution updates

**Version**: 1.0.0 | **Ratified**: 2025-11-29 | **Last Amended**: 2025-11-29
