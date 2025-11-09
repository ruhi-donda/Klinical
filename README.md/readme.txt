# Klinical

A web application that helps users discover suitable clinical trials using natural language queries. Klinical uses AI to interpret user descriptions and search the ClinicalTrials.gov database to find matching trials.

## Features

- **Natural Language Search**: Describe your situation in plain English - no need to know medical terminology
- **AI-Powered Matching**: Uses Dedalus Labs AI to understand your query and extract relevant information
- **Real Clinical Trial Data**: Connects directly to ClinicalTrials.gov API for up-to-date trial information
- **User-Friendly Interface**: Clean, simple design with clear, accessible language
- **Privacy-Focused**: No personal health information is stored

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework for the API
- **Dedalus Labs**: AI orchestration platform for natural language processing
- **ClinicalTrials.gov API v2**: Public API for clinical trial data
- **Python 3.13+**: Backend runtime

### Frontend
- **Vanilla JavaScript**: Simple, lightweight frontend
- **HTML/CSS**: Clean, modern UI design

## Prerequisites

- Python 3.13 or higher
- pip (Python package manager)
- A Dedalus Labs API key (for AI functionality)

## Installation

1. **Clone the repository**
  
   git clone <your-repo-url>
   cd klinical
   2. **Create a virtual environment**
  
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   3. **Install backend dependencies**
   cd backend
   pip install -r requirements.txt
   4. **Set up environment variables**
   Create a `.env` file in the `backend` directory:
   
   cd backend
   touch .env
      Add your Dedalus Labs API key:
   