# Lets Travel India AI - Frontend

The frontend application for Lets Travel India AI, an AI-powered India travel planning platform.

## Technology Stack

- React 19
- JavaScript
- Vite
- ESLint

## Features

- Travel planning interface.
- Destination selection.
- Personalized itinerary generation.
- Travel preferences and budget inputs.
- User registration and login.
- Saved itinerary viewing and deletion.
- Backend API integration.

## Prerequisites

- Node.js
- npm
- Running Lets Travel India AI backend.

## Installation

Install project dependencies:

```powershell
npm install
```

## Environment Configuration

Create `.env.local` in the frontend directory using `.env.example` as a reference.

Configure the backend API URL:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

## Development

Start the development server:

```powershell
npm run dev
```

## Production Build

```powershell
npm run build
```

## Code Quality

Run ESLint:

```powershell
npm run lint
```

## Backend Integration

The frontend communicates with the FastAPI backend through the configured API base URL.

Backend API documentation: http://127.0.0.1:8000/docs

## Repository

https://github.com/Anish7718/Lets-Travel-India-AI
