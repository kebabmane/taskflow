# Contributing to TaskFlow

Thank you for your interest in contributing to TaskFlow!

## Development Setup

1. Fork and clone the repository
2. Follow the setup instructions in the [README](README.md)

## Making Changes

1. Create a new branch from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes and ensure tests pass:
   ```bash
   # Backend
   cd backend && pytest

   # Frontend
   cd frontend && npm test
   ```

3. Commit your changes with a descriptive message

4. Push to your fork and open a pull request

## Code Style

- **Backend**: Follow PEP 8 guidelines
- **Frontend**: Use ESLint and Prettier configurations provided

## Pull Request Guidelines

- Keep PRs focused on a single change
- Include tests for new functionality
- Update documentation as needed
- Ensure CI checks pass before requesting review
