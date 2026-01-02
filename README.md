# JIRA AI Testcase Generator

A powerful web application that leverages AI to automatically generate comprehensive test cases from JIRA tickets. This tool helps QA teams save time by converting requirement descriptions, acceptance criteria, and technical specifications into detailed test cases.

## 🚀 Features

- **AI-Powered Test Generation**: Uses OpenAI's GPT models to generate intelligent test cases from JIRA tickets
- **Multi-Format Support**: Export test cases to Excel (.xlsx) format
- **PDF Processing**: Extract and process information from PDF attachments
- **Real-time JIRA Integration**: Connect directly to your JIRA instance to fetch tickets
- **Modern UI**: Clean, responsive interface built with React and Material-UI
- **Docker Support**: Fully containerized for easy deployment

## 📋 Prerequisites

- Docker and Docker Compose installed on your system
- OpenAI API key
- Access to a JIRA instance

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **Python 3.11**: Core programming language
- **OpenAI API**: AI model for test case generation
- **PyMuPDF**: PDF processing library
- **openpyxl**: Excel file manipulation
- **Uvicorn**: ASGI server

### Frontend
- **React 18**: UI framework
- **TypeScript**: Type-safe JavaScript
- **Material-UI (MUI)**: React component library
- **Vite**: Fast build tool and development server
- **Axios**: HTTP client for API requests

## 📦 Installation & Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd jira-ai-testcases
```

### 2. Environment Configuration

Create a `.env` file in the root directory with the following variables:

```env
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional - Custom OpenAI Configuration
OPENAI_BASE_URL=https://api.openai.com/v1/responses
OPENAI_MODEL=gpt-4.1
LLM_TEMPERATURE=0.2
LLM_MAX_TOKENS=3000

# JIRA Configuration
JIRA_BASE_URL=https://your-domain.atlassian.net
JIRA_USERNAME=your_email@example.com
JIRA_API_TOKEN=your_jira_api_token

# Application Settings
APP_NAME=JIRA AI Testcase Generator
APP_VERSION=1.0.0
DEBUG=true
CORS_ORIGINS=["http://localhost:3000"]

# Performance Settings
CACHE_TTL=3600
MAX_CACHE_SIZE=100
MAX_TESTCASES=80
MAX_RETRIES=3
SSL_VERIFY=false
```

### 3. Running with Docker Compose

```bash
# Build and start all services
docker-compose up --build

# Or run in detached mode
docker-compose up -d --build
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### 4. Development Setup (Optional)

If you prefer to run the services locally for development:

#### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

## 📚 API Documentation

Once the backend is running, you can access the interactive API documentation at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints

- `GET /` - Health check endpoint
- `POST /api/jira/fetch-ticket` - Fetch a JIRA ticket by key
- `POST /api/ai/generate-testcases` - Generate test cases from ticket data
- `POST /api/excel/export` - Export test cases to Excel
- `POST /api/pdf/extract` - Extract text from PDF files

## 🔧 Configuration

### JIRA Integration

To connect to JIRA, you'll need:
1. Your JIRA instance URL
2. A JIRA account with API access
3. An API token (generate from JIRA account settings)

### OpenAI Configuration

The application uses OpenAI's API for generating test cases. You can:
- Use the default GPT-4 model or specify a custom model
- Adjust temperature for creativity vs consistency
- Set max tokens for response length
- Use a custom OpenAI-compatible endpoint

## 🐳 Docker Architecture

The application uses a multi-container Docker setup:

### Services

1. **Backend Container**
   - Python 3.11 slim base image
   - Exposes port 8000
   - Volume mounts for live code reloading
   - Includes all Python dependencies

2. **Frontend Container**
   - Multi-stage build (Node.js build + Nginx serving)
   - Exposes port 80 (mapped to 3000 on host)
   - Optimized production build with Nginx

3. **Network**
   - Custom Docker network `jira-ai-network`
   - Enables service-to-service communication

## 📝 Usage Guide

1. **Access the Application**: Open http://localhost:3000 in your browser

2. **Configure Settings**: 
   - Enter your OpenAI API key
   - Set up JIRA connection details

3. **Generate Test Cases**:
   - Enter a JIRA ticket key (e.g., "PROJ-123")
   - Click "Fetch Ticket" to retrieve ticket details
   - Optionally upload PDF documents for additional context
   - Review the fetched information
   - Click "Generate Test Cases" to create test cases
   - Select desired test cases and export to Excel

### Excel Template Structure

The generated Excel file includes the following columns:
- **Sl.No.**: Serial number of the test case
- **Acceptance Criteria**: The acceptance criteria being tested
- **Scenarios**: Test scenario description
- **Test Steps**: Detailed steps to execute the test
- **Test Data**: Test data required for execution
- **Expected Results**: Expected outcomes after test execution
- **Actual Results**: Left blank for manual fill (Pass/Fail)
- **Test Coverage**: Coverage type (Unit/Integration/E2E/Manual)
- **QA Proof**: Optional field for automated scenarios

## 🚨 Troubleshooting

### Common Issues

1. **Localhost not accessible**
   - Ensure Docker containers are running: `docker-compose ps`
   - Check port mapping in docker-compose.yml
   - Try `127.0.0.1:3000` instead of `localhost:3000`

2. **CORS errors**
   - Verify CORS_ORIGINS in your .env file
   - Ensure frontend URL matches CORS configuration

3. **OpenAI API errors**
   - Check your API key is valid
   - Verify you have sufficient credits
   - Check rate limits and model availability

4. **JIRA connection issues**
   - Verify JIRA URL and credentials
   - Check API token permissions
   - Ensure SSL_VERIFY is set appropriately

### Logs

View container logs for debugging:
```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs frontend

# Follow logs in real-time
docker-compose logs -f
```

## 🔄 Development Workflow

### Making Changes

1. **Backend Changes**: 
   - Code is volume-mounted at `./backend/app:/app/app`
   - Changes auto-reload due to `--reload` flag

2. **Frontend Changes**:
   - Rebuild container: `docker-compose up --build frontend`
   - Or run locally with `npm run dev` for faster iteration

### Adding New Features

1. Backend: Add new routes in `backend/app/api/`
2. Frontend: Add components in `frontend/src/`
3. Update API documentation automatically with FastAPI

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at http://localhost:8000/docs
- Review container logs for error details

## 🗺️ Roadmap

- [ ] Support for additional test case formats
- [ ] Bulk test case generation from multiple tickets
- [ ] Test case template customization
- [ ] Integration with test management tools
- [ ] AI model fine-tuning for specific domains
- [ ] Advanced filtering and search capabilities
