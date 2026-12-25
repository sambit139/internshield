# InternShield Frontend

This directory contains the React + Vite frontend for **InternShield**, an AI-powered internship scam detection application.

The frontend allows users to submit internship or job offer text, communicate with the FastAPI backend, and view risk assessments, detected warning indicators, and recommended safety actions.

## Tech Stack

- React 19
- Vite
- JavaScript
- Lucide React

## Development

From this directory, install dependencies:

```bash
npm install
```

Configure the backend API URL in `.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the development server:

```bash
npm run dev
```

Build the production frontend:

```bash
npm run build
```

Run ESLint:

```bash
npm run lint
```

For complete project documentation, architecture, machine learning methodology, API details, screenshots, and deployment information, see the [main project README](../README.md).